public override bool CastTo<Q>(ref Q target)
{
    if (typeof(Q) == typeof(string)) { target = (Q)(object)Value; return true; }
    return base.CastTo(ref target);
}
