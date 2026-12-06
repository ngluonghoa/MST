"""CPU-aware execution width; lane identity and regression acceptance never change."""
from scripts.mst_ci_v2_plan import require


def execution_width(workers, cpu):
    """Unknown or fractional/limited CPU safely serializes the exact lane plan."""
    require(type(workers) is int and workers in (1, 2), "DISPATCH_WORKERS")
    require(type(cpu) is dict and "capacity" in cpu, "DISPATCH_CPU")
    capacity = cpu["capacity"]
    require(capacity is None or (type(capacity) is int and capacity >= 0),
            "DISPATCH_CPU")
    return workers if capacity is not None and capacity >= workers else 1


def execute_lanes(lanes, width, spawn):
    """Run each planned lane exactly once, in ordered waves; never retry failures."""
    lanes = tuple(lanes)
    require(type(width) is int and width in (1, 2) and lanes
            and len(set(lanes)) == len(lanes), "DISPATCH_PLAN")
    for offset in range(0, len(lanes), width):
        processes = [spawn(lane) for lane in lanes[offset:offset + width]]
        failures = [process.wait() for process in processes]
        require(not any(failures), "WORKER_EXIT")


def verify_execution(workers, receipt):
    """Recompute width from recorded CPU evidence, not aggregate-runner CPU."""
    cpu = receipt.get("cpu_evidence")
    width = execution_width(workers, cpu)
    require("cpu_capacity" in receipt and receipt["cpu_capacity"] == cpu["capacity"]
            and type(receipt.get("execution_workers")) is int
            and receipt["execution_workers"] == width, "OUTER_CPU_EVIDENCE")
    return width
