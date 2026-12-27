protected override void SolveHawa(IGH_DataAccess da){
    if(Params.Input[8].SourceCount>0&&!Params.Input[8].VolatileData.AllData(true).Any(v=>v!=null)){InputsMissing();Message="waiting for patches";return;}
    bool enable=false;da.GetData(5,ref enable);if(!enable){InputsMissing();Message="experimental: off";return;}
    double h=6,z0=.01,cs=.17,perturb=.02;da.GetData(1,ref h);da.GetData(2,ref z0);da.GetData(3,ref cs);da.GetData(4,ref perturb);
    if(new[]{h,z0,cs,perturb}.Any(v=>!double.IsFinite(v)))throw new ArgumentException("Use finite physical parameters");
    var spec=ReadObject(da,0);spec["collision"]="shifted-regularized-sgs-v1";
    spec["boundaries"]=new JsonArray("periodic","periodic","periodic","periodic","wall","slip");
    spec["neutral_precursor"]=new JsonObject{["schema"]=1,["experimental"]=true,["reference_height_m"]=h,["roughness_length_m"]=z0,["smagorinsky_constant"]=cs,["perturbation_fraction"]=perturb};
    int sample=0;double filter=0;da.GetData(6,ref sample);da.GetData(7,ref filter);
    spec["neutral_precursor"]!["wall_sample_index"]=sample;spec["neutral_precursor"]!["wall_filter_seconds"]=filter;
    var inputs=new List<global::Grasshopper.Kernel.Types.IGH_Goo>();da.GetDataList(8,inputs);
    if(inputs.Count>0){
        var patches=new JsonArray();foreach(var input in inputs){var value=input is HawaGoo hgoo?hgoo:(input as global::Grasshopper.Kernel.Types.GH_ObjectWrapper)?.Value as HawaGoo;if(value==null)throw new ArgumentException("Use Boundary Patch objects");var patch=value.Data;patch.Remove("kind");patch.Remove("label");patches.Add(patch);}
        spec["neutral_precursor"]!["mode"]="external";spec["boundary_set"]=new JsonObject{["schema"]=1,["patches"]=patches};spec["boundary_method"]="shifted-links-v1";
    }
    var report=View(new JsonObject{["op"]="check",["case"]=spec});if(report==null)return;
    AddRuntimeMessage(GH_RuntimeMessageLevel.Warning,"Experimental neutral model. V2 transfer uses numerical quality; inspect separate model/statistical limits. Walls lie half a cell outside the Z lattice planes.");
    da.SetData(0,new HawaGoo(spec));da.SetData(1,report.ToJsonString());
}
