protected override void SolveHawa(IGH_DataAccess da){
    bool run=false,pause=false,restore=false;int budget=10;double mutation=.15,fitness=0;string id="";
    da.GetData(3,ref run);da.GetData(4,ref pause);da.GetData(5,ref budget);da.GetData(6,ref mutation);da.GetData(7,ref restore);
    var sliders=Params.Input[0].Sources.OfType<GH_NumberSlider>().ToArray();
    if(sliders.Length==0 || sliders.Length!=Params.Input[0].Sources.Count)throw new ArgumentException("Connect gene sliders directly to Genes");
    if(budget<1 || !double.IsFinite(mutation)||mutation<=0||mutation>1)throw new ArgumentException("Budget >= 1; mutation > 0 and <= 1");
    if(first){first=false;requireOff=run;previousRun=run;}
    if(!run)requireOff=false;
    if(run&&!previousRun){count=0;best=double.PositiveInfinity;bestGenes=null;seen=null;history.Clear();}
    if(!run || pause){generation++;scheduled=false;}
    if(!run)pending=null;
    previousRun=run;
    if(restore&&!previousRestore&&!run&&bestGenes!=null){var values=(decimal[])bestGenes.Clone();Schedule(sliders,values);}
    previousRestore=restore;
    string state=!run?"stopped":requireOff?"enable again":pause?"paused":count>=budget?"completed":"waiting";
    if(run&&!requireOff&&!pause&&count<budget&&da.GetData(1,ref fitness)&&da.GetData(2,ref id)&&id!=seen){
        if(!double.IsFinite(fitness))throw new ArgumentException("Fitness must be finite");
        seen=id;count++;var genes=sliders.Select(s=>s.CurrentValue).ToArray();
        history.Add($"{count}: {fitness:g9}; genes {string.Join(", ",genes)}; candidate {id}");
        if(fitness<best){best=fitness;bestGenes=genes;}
        if(count<budget){
            var next=sliders.Select((s,i)=>Math.Clamp(bestGenes![i]+(decimal)((random.NextDouble()*2-1)*mutation)*(s.Slider.Maximum-s.Slider.Minimum),s.Slider.Minimum,s.Slider.Maximum)).ToArray();
            pending=next;state="next candidate";
        }else state="completed";
    }
    if(run&&!pause&&!requireOff&&pending!=null&&!scheduled)Schedule(sliders,pending,true);
    if(bestGenes!=null){da.SetData(0,best);da.SetDataList(1,bestGenes.Select(x=>(double)x));}
    da.SetDataList(2,history);da.SetData(3,$"{state}: {count}/{budget}");Message=state;
}
