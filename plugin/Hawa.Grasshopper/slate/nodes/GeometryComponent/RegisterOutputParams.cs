protected override void RegisterOutputParams(GH_OutputParamManager p)
{
    p.AddGenericParameter("Geometry", "G", "Voxelized obstacles", GH_ParamAccess.item);
    p.AddIntegerParameter("Solid cells", "N", "Occupied lattice sites", GH_ParamAccess.item);
}
