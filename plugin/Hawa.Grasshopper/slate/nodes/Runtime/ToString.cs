public override string ToString() => Data["label"]?.GetValue<string>() ?? TypeName;
