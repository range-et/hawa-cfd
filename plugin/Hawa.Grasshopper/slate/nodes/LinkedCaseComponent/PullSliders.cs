private void PullSliders(CaseState c)
{
    var updates = new List<(GH_NumberSlider Slider, decimal Value)>();
    for (int i = 0; i < 3; i++) if (Params.Input[i].Sources.Count == 1 && Params.Input[i].Sources[0] is GH_NumberSlider slider) {
        decimal value = (decimal)c.Value(CaseHub.Parameters[i].Key);
        if (value < slider.Slider.Minimum || value > slider.Slider.Maximum || Math.Abs((double)(Math.Round(value, slider.Slider.DecimalPlaces) - value)) > 1e-9) throw new Exception("Linked slider cannot represent the native value; extend its range or precision");
        if (Math.Abs((double)(slider.CurrentValue - value)) > 1e-9) updates.Add((slider, value));
    }
    // Validate the whole pull before touching any slider.
    foreach (var update in updates) { update.Slider.SetSliderValue(update.Value); update.Slider.ExpireSolution(false); }
}
