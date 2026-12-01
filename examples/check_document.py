"""Example read-only script: inspect the active Fusion 360 document and timeline health."""

import adsk.core
import adsk.fusion


def run(_context: str):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    design = adsk.fusion.Design.cast(app.activeProduct)

    print(f"Fusion Version : {app.version}")
    print(f"Active Document: {doc.name if doc else 'None'}")
    if not design:
        print("No active Fusion Design workspace.")
        return

    root = design.rootComponent
    print(f"Units          : {design.unitsManager.defaultLengthUnits}")
    print(f"Root Bodies    : {root.bRepBodies.count}")
    print(f"Sub-components : {root.occurrences.count}")

    unhealthy = []
    for i in range(design.timeline.count):
        item = design.timeline.item(i)
        if item.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
            unhealthy.append((item.name, item.errorOrWarningMessage))

    print(f"Timeline Items : {design.timeline.count} ({len(unhealthy)} warnings/errors)")
    for name, msg in unhealthy:
        print(f"  [!] {name}: {msg}")
