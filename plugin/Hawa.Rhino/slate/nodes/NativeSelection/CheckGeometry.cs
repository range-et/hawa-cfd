private static void CheckGeometry(GeometryBase geometry, string obstacle)
{
    if (geometry is Mesh m)
    {
        // Cheap selection check; detailed intersection work runs in Prepare.
        // Invalid/open meshes get the same safe structural diagnostic as GH.
        if (!m.IsValid || !m.IsClosed)
            ObstaclePreflight.Require(m, obstacle);
        return;
    }
    if (geometry is Brep b && b.IsValid && b.IsSolid)
        return;
    throw new ArgumentException($"{obstacle}: select valid closed meshes or closed solid Breps. Repair open geometry before running.");
}
