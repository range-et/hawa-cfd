public override IGH_Goo Duplicate() => new HawaGoo(Data.DeepClone().AsObject());
