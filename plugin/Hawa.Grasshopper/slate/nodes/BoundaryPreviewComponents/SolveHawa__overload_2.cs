protected override void SolveHawa(IGH_DataAccess da){
    var spec=ReadObject(da,0);var inputs=new List<global::Grasshopper.Kernel.Types.IGH_Goo>();da.GetDataList(1,inputs);var patches=new JsonArray();
    foreach(var input in inputs){var value=input is HawaGoo h?h:(input as global::Grasshopper.Kernel.Types.GH_ObjectWrapper)?.Value as HawaGoo;if(value==null)throw new ArgumentException("Use Boundary Patch objects");var p=value.Data;p.Remove("kind");p.Remove("label");patches.Add(p);}
    var initial=Rhino.Geometry.Vector3d.Zero;da.GetData(2,ref initial);if(!initial.IsValid)throw new ArgumentException("Finite initial velocity required");
    spec["boundary_set"]=new JsonObject{["schema"]=1,["patches"]=patches};spec["boundary_method"]="hawa-nee-v1";spec["initial_velocity"]=Numbers(new[]{initial.X,initial.Y,initial.Z});
    var report=View(new JsonObject{["op"]="check",["case"]=spec});if(report==null)return;
    da.SetData(0,new HawaGoo(spec));da.SetData(1,report.ToJsonString());
}
