public static JsonObject DefaultSetup() => new()
{
    ["mode"] = "block",
    ["curved_walls"] = false,
    ["objects"] = new JsonArray(),
    ["origin"] = new JsonArray(0d, 0d, 0d),
    ["size"] = new JsonArray(8d, 6d, 4d),
    ["viscosity"] = .1,
    ["density"] = 1.225,
    ["mach"] = .04,
    ["fluid_preset"] = "custom",
    ["collision"] = "auto",
    ["boundaries"] = new JsonArray("inlet", "outlet", "periodic", "periodic", "wall", "slip")
};
