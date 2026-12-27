private void Schedule(GH_NumberSlider[] sliders,decimal[] values,bool candidate=false){
    var document=OnPingDocument();int expected=generation;scheduled=true;
    document?.ScheduleSolution(100,_=>{
        if(Locked||OnPingDocument()!=document||generation!=expected)return;
        scheduled=false;
        var old=sliders.Select(s=>s.CurrentValue).ToArray();
        for(int i=0;i<sliders.Length;i++)sliders[i].SetSliderValue(values[i]);
        if(candidate && sliders.Select(s=>s.CurrentValue).SequenceEqual(old)){
            // Rounding or a bound can erase a mutation. Move by one slider tick.
            for(int i=0;i<sliders.Length;i++){
                decimal tick=(decimal)Math.Pow(10,-sliders[i].Slider.DecimalPlaces);
                decimal next=old[i]+tick<=sliders[i].Slider.Maximum?old[i]+tick:old[i]-tick;
                if(next>=sliders[i].Slider.Minimum&&next<=sliders[i].Slider.Maximum){sliders[i].SetSliderValue(next);break;}
            }
        }
        if(candidate){
            pending=null;
            // Distinct genes can share the same voxel mask. Force a fresh candidate ID.
            foreach(var source in Params.Input[1].Sources)
                {if(source.Attributes.GetTopLevel.DocObject is EvaluateComponent evaluation)evaluation.RequestCandidate();
                if(source.Attributes.GetTopLevel.DocObject is MotionEvaluateComponent moving)moving.RequestCandidate();}
            ExpireSolution(false);
        }
    });
}
