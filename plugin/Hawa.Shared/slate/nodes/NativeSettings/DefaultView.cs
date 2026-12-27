public static JsonObject DefaultView() => new()
{
    ["axis"] = 2,
    ["position"] = .5,
    ["palette"] = "blue-green",
    ["auto_range"] = true,
    ["min"] = 0d,
    ["max"] = 1d,
    ["domain"] = true,
    ["body"] = true,
    ["field"] = true,
    ["annotations"] = true,
    ["show_vectors"] = false,
    ["vector_projection"] = "in-plane",
    ["vector_stride"] = 2
};
