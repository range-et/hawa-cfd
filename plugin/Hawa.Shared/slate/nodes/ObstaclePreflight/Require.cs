public static void Require(Mesh mesh, string obstacle, CancellationToken token = default)
{
    var error = Error(mesh, obstacle, token);
    if (error != null)
        throw new ArgumentException(error);
}
