protected override void RegisterOutputParams(GH_OutputParamManager p)
{
    p.AddGenericParameter("Field", "F", "Selected accepted immutable field capture", GH_ParamAccess.item);
    p.AddMeshParameter("Selected mesh", "M", "Same selected candidate mesh in model coordinates", GH_ParamAccess.item);
    p.AddVectorParameter("Force", "F", "Whole-body mean fluid force in world axes, N", GH_ParamAccess.item);
    p.AddVectorParameter("Moment", "M", "Whole-body mean moment about Pivot, world axes, N m", GH_ParamAccess.item);
    p.AddNumberParameter("CL", "CL", "Aligned coefficients; null for unusable cases", GH_ParamAccess.list);
    p.AddNumberParameter("CD", "CD", "Aligned coefficients; null for unusable cases", GH_ParamAccess.list);
    p.AddNumberParameter("CM", "CM", "Aligned pitching coefficients; null for unusable cases", GH_ParamAccess.list);
    p.AddTextParameter("Cases", "C", "Ordered candidate IDs, state and rejection reason", GH_ParamAccess.list);
    p.AddTextParameter("Report", "R", "Study progress and limitations", GH_ParamAccess.item);
    p.AddTextParameter("Identity", "ID", "Selected candidate, capture and mean-window provenance", GH_ParamAccess.item);
    p.AddNumberParameter("Angles", "A", "Aligned operating angles in degrees", GH_ParamAccess.list);
    p.AddNumberParameter("Speeds", "U", "Aligned operating speeds in m/s", GH_ParamAccess.list);
    p.AddNumberParameter("Lift", "L", "Whole-body mean force projected on world +Z, N", GH_ParamAccess.item);
    p.AddNumberParameter("Drag", "D", "Whole-body mean force projected on world +X, N", GH_ParamAccess.item);
}
