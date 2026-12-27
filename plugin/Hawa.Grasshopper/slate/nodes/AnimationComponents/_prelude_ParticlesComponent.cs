public const string Removed="Hawa Particles was removed. Use Flow Display on a Playback frame, or Streamlines on a live Solution.";
public ParticlesComponent():base("Hawa Particles","Particles","Removed. Opens old definitions only; use Flow Display on a Playback frame, or Streamlines on a live Solution.","11 Animation"){}
public override GH_Exposure Exposure=>GH_Exposure.hidden;
public override Guid ComponentGuid=>new("a7bb3b0a-ae4f-42ae-9301-a3c55f077133");
