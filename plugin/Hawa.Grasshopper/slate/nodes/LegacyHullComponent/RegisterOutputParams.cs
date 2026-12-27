protected override void RegisterOutputParams(GH_OutputParamManager p) {
    p.AddMeshParameter("Hull", "H", "Closed hull for Hawa Geometry", GH_ParamAccess.item);
    p.AddCurveParameter("Sections", "S", "Editable-preview station polylines", GH_ParamAccess.list);
    p.AddNumberParameter("Volume", "V", "Actual closed mesh volume in cubic meters", GH_ParamAccess.item);
    p.AddTextParameter("Dimensions", "D", "Hull dimensions and physical scope", GH_ParamAccess.item);
}
