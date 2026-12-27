protected override void SolveHawa(IGH_DataAccess da){
    string face="",kind="",profile="",backflow="velocity";int axis=1;double pressure=0;var velocity=Rhino.Geometry.Vector3d.Zero;
    da.GetData(0,ref face);da.GetData(1,ref kind);da.GetData(2,ref velocity);da.GetData(3,ref pressure);da.GetData(4,ref profile);da.GetData(5,ref axis);
    da.GetData(6,ref backflow);backflow=backflow.Trim().ToLowerInvariant();if(backflow!="velocity"&&backflow!="pressure")throw new ArgumentException("Backflow mode: velocity or pressure");
    face=face.Trim().ToLowerInvariant();kind=kind.Trim().ToLowerInvariant();profile=profile.Trim().ToLowerInvariant();
    if(!velocity.IsValid||!double.IsFinite(pressure))throw new ArgumentException("Finite velocity and pressure required");
    var c=new JsonObject{["type"]=kind};
    if(kind=="velocity"||kind=="wall"||kind=="open")c["velocity"]=Numbers(new[]{velocity.X,velocity.Y,velocity.Z});
    if(kind=="pressure"||kind=="open")c["pressure_pa"]=pressure;
    if(kind=="open")c["backflow_mode"]=backflow;
    if(kind=="velocity"||kind=="open"){c["profile"]=profile;if(profile=="parabolic")c["profile_axis"]=axis;}
    da.SetData(0,new HawaGoo(new JsonObject{["kind"]="BoundaryPatch",["label"]=face+" / "+kind,["id"]=face,["face"]=face,["condition"]=c}));
}
