protected override void SolveHawa(IGH_DataAccess da)
{
    bool init = false; da.GetData(0, ref init);
    da.SetData(1, "Lettuce: Copyright (c) 2019 Andreas Kraemer, MIT; original authors retained. Butterfly by Ladybug Tools: GPL-3.0+ workflow reference; no source included. See THIRD_PARTY_NOTICES.md.");
    da.SetData(0, init ? EmbeddedRuntime.Call(new JsonObject { ["op"] = "info" }).ToJsonString() : "Set Initialize true to prepare Hawa's embedded runtime");
}
