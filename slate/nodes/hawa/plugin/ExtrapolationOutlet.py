class ExtrapolationOutlet(lt.Boundary):
    """Zero normal population gradient at X+. Requires an outgoing flow.

    Copy all populations from the adjacent post-collision fluid plane before
    streaming. This is an approximate outflow, not a nonreflecting boundary.
    """
