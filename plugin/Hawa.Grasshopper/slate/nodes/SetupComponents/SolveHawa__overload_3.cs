protected override void SolveHawa(IGH_DataAccess da)
{
    double u = 1, nu = 1.5e-5, rho = 1.225, ma = .05; string model = "regularized";
    da.GetData(0, ref u); da.GetData(1, ref nu); da.GetData(2, ref rho); da.GetData(3, ref model); da.GetData(4, ref ma);
    if (new[] { u, nu, rho, ma }.Any(v => !double.IsFinite(v) || v <= 0)) throw new ArgumentException("Physical parameters must be finite and positive");
    da.SetData(0, new HawaGoo(new JsonObject { ["kind"] = "Physics", ["label"] = $"{model}, U={u:g3} m/s", ["speed"] = u, ["viscosity"] = nu, ["density"] = rho, ["mach"] = ma, ["collision"] = model.ToLowerInvariant() }));
}
