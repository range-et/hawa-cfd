public override bool Read(GH_IReader reader)
{
    // Only these components gained trailing parameters. Read the original
    // parameter count first so GH preserves the archived wire GUIDs.
    var minimum=GetType().Name switch {
        "GeometryComponent" => (2,2), "WindTunnelComponent" => (4,3),
        "EvaluateComponent" => (6,4), "PolarComponent" => (4,6),
        "NeutralPrecursorComponent" => (6,2), "BoundaryCaptureComponent" => (4,3),
        "BoundaryPatchComponent" => (6,1), "CheckpointComponent" => (4,1),
        "VectorsComponent" => (3,1), "WingAnalysisComponent" => (6,4),
        _ => (Params.Input.Count,Params.Output.Count)
    };
    int inputs=0,outputs=0;
    while(reader.ChunkExists("param_input",inputs))inputs++;
    while(reader.ChunkExists("param_output",outputs))outputs++;
    if(inputs<minimum.Item1||outputs<minimum.Item2||inputs>Params.Input.Count||outputs>Params.Output.Count)
        return base.Read(reader); // Preserve GH's diagnostics for unrelated corruption.
    var appendedInputs=Params.Input.Skip(inputs).ToArray();
    var appendedOutputs=Params.Output.Skip(outputs).ToArray();
    foreach(var param in appendedInputs)Params.UnregisterInputParameter(param,true);
    foreach(var param in appendedOutputs)Params.UnregisterOutputParameter(param,true);
    try { return base.Read(reader); }
    finally {
        foreach(var param in appendedInputs)Params.RegisterInputParam(param);
        foreach(var param in appendedOutputs)Params.RegisterOutputParam(param);
        // Existing frame-port GUIDs/wires remain intact. These views now
        // collect several immutable frames into one world-space display.
        if(ComposesFrames)
            Params.Input[0].Access=GH_ParamAccess.list;
        Params.OnParametersChanged();
    }
}
