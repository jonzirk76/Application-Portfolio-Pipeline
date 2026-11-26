"""Additive CLI boundary for review operations; no implicit project mutations."""

from pathlib import Path

from .model import atomic_write
from .review import decode, encoded, read_package, review_package, write_review
from .review_changes import apply_change, load_request, propose_change


def add_commands(commands):
    review = commands.add_parser("review-package", help="Check an issued cut ZIP against the selected project")
    review.add_argument("package", type=Path)
    review.add_argument("--out", type=Path, required=True)
    review.add_argument("--with-evidence", action="store_true", help="Copy bounded original artifacts below the output")
    propose = commands.add_parser("propose-review-change", help="Preview a proposed measurement correction")
    propose.add_argument("review", type=Path)
    propose.add_argument("occurrence_id")
    propose.add_argument("key")
    propose.add_argument("value", type=float)
    propose.add_argument("--unit", choices=("in", "mm"), default="in")
    propose.add_argument("--rationale", required=True)
    propose.add_argument("--out", type=Path, required=True)
    apply = commands.add_parser("apply-review-change", help="Accept a request and regenerate/revalidate")
    apply.add_argument("request", type=Path)
    apply.add_argument("--accept", action="store_true")
    apply.add_argument("--reviewer", required=True)
    apply.add_argument("--out", type=Path, required=True, help="New operation directory; existing paths rejected")
    demo = commands.add_parser("review-demo", help="Generate isolated synthetic review/correction examples")
    demo.add_argument("--out", type=Path, default=Path("build/review-demo"))


def guard_outputs(paths, inputs):
    for path in paths:
        if path.resolve() in {p.resolve() for p in inputs}:
            raise ValueError("Review output must not overwrite an input")


def run(args, project):
    if args.command == "review-package":
        data = args.package.read_bytes()
        package = read_package(data)
        outputs = [args.out / "review.json", args.out / "review.md"]
        if args.with_evidence:
            outputs += [args.out / "artifacts" / name for name in package.files]
        guard_outputs(outputs, [args.project, args.package])
        report = review_package(project, data)
        write_review(report, args.out)
        if args.with_evidence:
            for name, content in package.files.items():
                path = args.out / "artifacts" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
        print(f"Review: {args.out / 'review.md'} / {report['summary']}")
        return 1 if report["summary"]["fail"] else 0
    if args.command == "propose-review-change":
        guard_outputs([args.out], [args.project, args.review])
        request = propose_change(project, decode(args.review.read_bytes()), args.occurrence_id,
                                 args.key, args.value, args.unit, args.rationale)
        atomic_write(args.out, encoded(request).decode())
        print(f"Proposed request: {args.out}; no project changes applied")
        return 0
    if args.command == "apply-review-change":
        result = apply_change(args.project, load_request(args.request), args.out,
                              args.reviewer, args.accept)
        print(f"Correction {result['status']}: {args.out / 'correction.json'}")
        return 1 if result["revalidation_summary"]["fail"] else 0
    if args.command == "review-demo":
        from .review_demo import run_demo

        run_demo(args.project, args.out)
        print(f"Review demo: {args.out / 'README.md'}")
        return 0
    return None
