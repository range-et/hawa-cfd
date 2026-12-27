public double Value(string key) => key switch { "speed" => Speed, "cell" => Cell, "width" => Width, _ => throw new ArgumentException("Unknown parameter") };
