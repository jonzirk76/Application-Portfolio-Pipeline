"""Optional IFC4 geometry using the repository's existing IfcOpenShell runtime."""

import uuid

from .model import atomic_write, digest, geometry


def export_ifc(p, path):
    g = geometry(p)
    thickness = p["measurements"]["drywall_thickness"]["value"]
    if "pieces" not in g or thickness is None or g["cover"] is None:
        raise ValueError(
            "IFC export needs a valid cutback/opening layout, drywall thickness and cover overlap; no placeholder dimensions are exported"
        )
    try:
        import ifcopenshell
        import numpy as np
        from ifcopenshell.api import aggregate, context, project, pset, root, spatial, unit
        from ifcopenshell.api import geometry as geom
    except ImportError:
        raise ImportError(
            "Use ../fluidstack-change-auditor/.venv/bin/python -m workbench export-ifc (existing IfcOpenShell environment)"
        ) from None
    model = project.create_file(version="IFC4")
    proj = root.create_entity(model, ifc_class="IfcProject", name=p["title"])
    unit.assign_unit(
        model,
        units=[
            unit.add_si_unit(model, unit_type="LENGTHUNIT"),
            unit.add_si_unit(model, unit_type="AREAUNIT"),
            unit.add_si_unit(model, unit_type="VOLUMEUNIT"),
        ],
    )
    site = root.create_entity(model, ifc_class="IfcSite", name="Owner's garage")
    building = root.create_entity(model, ifc_class="IfcBuilding", name="Repair study")
    storey = root.create_entity(
        model, ifc_class="IfcBuildingStorey", name="Cutback bottom-left datum"
    )
    for parent, child in ((proj, site), (site, building), (building, storey)):
        aggregate.assign_object(model, products=[child], relating_object=parent)
    parent = context.add_context(model, context_type="Model")
    body = context.add_context(
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=parent,
    )
    inch = 0.0254

    def box(identifier, title, b, kind="IfcBuildingElementProxy"):
        element = root.create_entity(model, ifc_class=kind, name=title)
        element.GlobalId = ifcopenshell.guid.compress(
            uuid.uuid5(uuid.NAMESPACE_URL, f"workbench:{p['id']}:{identifier}").hex
        )
        element.Tag = identifier
        spatial.assign_container(model, products=[element], relating_structure=storey)
        if b.get("points"):
            points = [model.create_entity("IfcCartesianPoint", Coordinates=(
                (px - b["x"]) * inch, (py - b["y"]) * inch)) for px, py in b["points"]]
            curve = model.create_entity("IfcPolyline", Points=points + points[:1])
            holes = []
            for outline in b.get("holes", []):
                inner = [model.create_entity("IfcCartesianPoint", Coordinates=(
                    (px-b["x"])*inch, (py-b["y"])*inch)) for px, py in outline]
                holes.append(model.create_entity("IfcPolyline", Points=inner+inner[:1]))
            profile = (model.create_entity("IfcArbitraryProfileDefWithVoids", ProfileType="AREA",
                                           OuterCurve=curve, InnerCurves=holes) if holes else
                       model.create_entity("IfcArbitraryClosedProfileDef", ProfileType="AREA", OuterCurve=curve))
        else:
            profile = model.create_entity(
                "IfcRectangleProfileDef", ProfileType="AREA",
                XDim=b["width"] * inch, YDim=b["height"] * inch,
            )
        representation = geom.add_profile_representation(
            model, context=body, profile=profile, depth=b["depth"] * inch
        )
        geom.assign_representation(model, product=element, representation=representation)
        matrix = np.eye(4)
        # Workbench y is elevation; map to IFC Z-up with outward depth along -Y.
        matrix[:3, :3] = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
        offset_x, offset_y = (0, 0) if b.get("points") else (b["width"] / 2, b["height"] / 2)
        matrix[:3, 3] = np.array([b["x"] + offset_x, -b["z"], b["y"] + offset_y]) * inch
        geom.edit_object_placement(model, product=element, matrix=matrix)
        properties = pset.add_pset(model, product=element, name="Workbench_Record")
        pset.edit_pset(
            model,
            pset=properties,
            properties={
                "ProjectId": p["id"],
                "Revision": p["revision"],
                "SourceSHA256": digest(p),
                "LayoutStatus": g["status"],
                "Purpose": identifier,
                "ReviewState": "Study geometry; supports, fasteners and wall assembly not modeled",
            },
        )

    for piece in g["pieces"]:
        box(piece["id"], piece["id"], {**piece, "z": -thickness, "depth": thickness}, "IfcPlate")
    cover = g["cover"]
    box(
        cover["id"],
        "Temporary removable drywall cover — proposed surface mount",
        {**cover, "z": 0, "depth": thickness},
        "IfcPlate",
    )
    for obstacle in p["access"]["obstacles"]:
        box(f"obstacle:{obstacle['id']}", f"Obstacle: {obstacle['id']}", obstacle["box"])
    for purpose, envelope in p["access"]["envelopes"].items():
        if envelope["box"] is not None:
            box(f"envelope:{purpose}", f"Clearance envelope: {purpose}", envelope["box"])
    atomic_write(path, model.to_string())
