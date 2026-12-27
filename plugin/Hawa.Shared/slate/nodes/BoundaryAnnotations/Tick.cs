static Line Tick(Frame f, int face, double l) => new(Anchor(f, face), Anchor(f, face) + Normal(f, face) * (-l / 2));
