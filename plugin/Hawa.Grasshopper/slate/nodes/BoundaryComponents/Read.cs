public override bool Read(GH_IO.Serialization.GH_IReader reader){bool ok=base.Read(reader);Params.Input[0].Optional=true;Params.Input[1].Optional=true;return ok;}
