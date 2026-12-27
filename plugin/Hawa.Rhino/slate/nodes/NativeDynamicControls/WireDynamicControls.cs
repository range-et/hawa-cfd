private void WireDynamicControls()
{
    foreach (var input in origin.Concat(size).Concat(new[] { viscosity, density, mach }))
        input.ValueChanged += SetupChanged;
    curvedWalls.CheckedChanged += SetupChanged;
    collision.SelectedIndexChanged += SetupChanged;
    for (int index = 2; index < boundaries.Length; index++)
    {
        int face = index;
        boundaries[index].SelectedIndexChanged += (_, _) =>
        {
            BoundaryChanged(face);
        };
    }
    axis.SelectedIndexChanged += ViewChanged;
    palette.SelectedIndexChanged += ViewChanged;
    foreach (var input in new[] { position, low, high })
        input.ValueChanged += ViewChanged;
    foreach (var input in new[] { autoRange, showDomain, showBody, showField, showAnnotations })
        input.CheckedChanged += ViewChanged;
}
