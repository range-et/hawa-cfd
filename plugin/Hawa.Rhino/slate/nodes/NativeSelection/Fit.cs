private static void Fit(JsonObject setup, BoundingBox b, double cell)
{
    double h = Math.Max(cell * 2, Math.Max(b.Diagonal.Y, b.Diagonal.Z));
    var origin = b.Min - new Vector3d(2 * h, h, h);
    var end = b.Max + new Vector3d(4 * h, h, h);
    setup["origin"] = new JsonArray(origin.X, origin.Y, origin.Z);
    setup["size"] = new JsonArray(end.X - origin.X, end.Y - origin.Y, end.Z - origin.Z);
}
