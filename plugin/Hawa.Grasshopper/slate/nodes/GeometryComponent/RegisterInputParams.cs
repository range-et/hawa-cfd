protected override void RegisterInputParams(GH_InputParamManager p)
{
    p.AddGenericParameter("Domain", "D", "Hawa Domain", GH_ParamAccess.item);
    p.AddMeshParameter("Obstacles", "M", "Closed solid meshes", GH_ParamAccess.list);
    p[1].Optional = true;
    p.AddBooleanParameter("Curved walls", "W", "Compute link/surface intersections for interpolated bounce-back", GH_ParamAccess.item, false);
    p.AddBrepParameter("Solid Breps", "S", "Optional closed solid Breps; meshed in the background with cell-dependent tolerance. Existing meshes retain their supplied shape.", GH_ParamAccess.list);
    p[3].Optional = true;
}
