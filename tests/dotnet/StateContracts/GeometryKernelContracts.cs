using Hawa.Shared;
using Rhino.Geometry;

// These exercise Hawa's decisions around scripted kernel answers. They do not
// claim Rhino intersection/meshing accuracy or qualify real user geometry.
static class GeometryKernelContracts
{
    public static void Run(Action<string,Action> test,Action<bool,string> assert)
    {
        void Reject(Action action){bool rejected=false;try{action();}catch(ArgumentException){rejected=true;}assert(rejected,"Invalid geometry contract accepted");}
        test("containment rejects bounds misses and merges coincident seam hits",()=>{
            var bounds=new BoundingBox(new(-1,-1,-1),new(1,1,1));var mesh=new Mesh();int queries=0;
            mesh.Hits=line=>{queries++;assert(Math.Abs((line.To-line.From).Length-(3*bounds.Diagonal.Length+1e-6))<1e-10,"Parity ray reach changed");return new[]{new Point3d(.25,0,0),new Point3d(.25+1e-9,0,0)};};
            assert(!MeshContainment.Contains(mesh,bounds,new(2,0,0),1e-6)&&queries==0,"Bounds miss called native intersection");
            assert(MeshContainment.Contains(mesh,bounds,new(0,0,0),1e-6)&&queries==3,"Duplicate seam hits changed parity");
            mesh.Hits=line=>new[]{new Point3d(.25,0,0),new Point3d(.5,0,0)};
            assert(!MeshContainment.Contains(mesh,bounds,new(0,0,0),1e-6),"Even intersections became interior");
            mesh.Closest=(p,t)=>new MeshPoint(p);
            assert(MeshContainment.Contains(mesh,bounds,new(0,0,0),1e-6),"Surface point lost");
        });
        // Analytic box: exact closest point and segment/box crossings, as Rhino reports them.
        Mesh Box(Point3d lo,Point3d hi){
            var mesh=new Mesh();double[] l={lo.X,lo.Y,lo.Z},h={hi.X,hi.Y,hi.Z};
            mesh.Closest=(p,t)=>{double[] q={p.X,p.Y,p.Z},c=new double[3];bool inside=true;
                for(int a=0;a<3;a++){c[a]=Math.Clamp(q[a],l[a],h[a]);inside&=q[a]>l[a]&&q[a]<h[a];}
                if(inside){double gap=double.PositiveInfinity;for(int a=0;a<3;a++)foreach(double f in new[]{l[a],h[a]})if(Math.Abs(q[a]-f)<gap){gap=Math.Abs(q[a]-f);c=(double[])q.Clone();c[a]=f;}}
                var near=new Point3d(c[0],c[1],c[2]);return near.DistanceTo(p)<=t?new MeshPoint(near):null;};
            mesh.Hits=line=>{double[] o={line.From.X,line.From.Y,line.From.Z},d={line.To.X-o[0],line.To.Y-o[1],line.To.Z-o[2]};double t0=0,t1=1;
                for(int a=0;a<3;a++){double u=(l[a]-o[a])/d[a],v=(h[a]-o[a])/d[a];t0=Math.Max(t0,Math.Min(u,v));t1=Math.Min(t1,Math.Max(u,v));}
                if(t0>t1)return Array.Empty<Point3d>();
                return new[]{t0,t1}.Where(t=>t>0&&t<1).Select(t=>new Point3d(o[0]+t*d[0],o[1]+t*d[1],o[2]+t*d[2])).ToArray();};
            return mesh;}
        test("containment keeps faces on lattice planes on both sides of an axis box",()=>{
            int Count(double dx,double origin,int a,int b,double shift){
                var lo=new Point3d(origin+a*dx+shift,origin+a*dx+shift,origin+a*dx+shift);var hi=new Point3d(origin+b*dx+shift,origin+b*dx+shift,origin+b*dx+shift);
                var mesh=Box(lo,hi);var bounds=new BoundingBox(lo,hi);int n=0;
                for(int i=a-2;i<=b+2;i++)for(int j=a-2;j<=b+2;j++)for(int k=a-2;k<=b+2;k++)
                    if(MeshContainment.Contains(mesh,bounds,new Point3d(origin+i*dx,origin+j*dx,origin+k*dx),dx*1e-5))n++;
                return n;}
            // Faces on node planes: both face layers are solid (surface counts as inside) at every spacing,
            // origin and sub-tolerance shift; 0.7 = 7*0.1 is one case the unpadded bounds lost.
            foreach(double dx in new[]{.5,.25,.2,.1,.3})foreach(double origin in new[]{0,.1,1000.1})foreach(double shift in new[]{0,1e-6*dx,-1e-6*dx}){
                int got=Count(dx,origin,3,7,shift);assert(got==125,$"dx {dx} origin {origin} shift {shift}: {got} of 125 nodes");}
            // Literal CAD coordinates against computed node positions: 7*0.1 = 0.7000000000000001.
            var cad=Box(new(.3,.3,.3),new(.7,.7,.7));int literal=0;
            for(int i=1;i<=9;i++)for(int j=1;j<=9;j++)for(int k=1;k<=9;k++)
                if(MeshContainment.Contains(cad,new BoundingBox(new(.3,.3,.3),new(.7,.7,.7)),new Point3d(i*.1,j*.1,k*.1),.1*1e-5))literal++;
            assert(literal==125,$"Literal 0.3..0.7 cube at dx 0.1: {literal} of 125 nodes");
            // Shifted beyond the tolerance, the high layer correctly leaves the box.
            assert(Count(.5,0,3,7,-1e-3)==64,"A face beyond the tolerance stayed solid");
        });
        // Analytic oriented box rotated about Z: exact local closest point and ray/slab crossings.
        (Mesh Mesh, BoundingBox Bounds, Func<Point3d,double,bool> AnalyticContains) RotatedBox(Point3d center, double half, double angleDeg){
            double rad=angleDeg*Math.PI/180.0, cos=Math.Cos(rad), sin=Math.Sin(rad);
            Point3d ToLocal(Point3d p){double dx=p.X-center.X, dy=p.Y-center.Y, dz=p.Z-center.Z; return new(cos*dx+sin*dy, -sin*dx+cos*dy, dz);}
            Point3d ToWorld(Point3d q)=>new(center.X+cos*q.X-sin*q.Y, center.Y+sin*q.X+cos*q.Y, center.Z+q.Z);
            Vector3d DirToLocal(Vector3d v)=>new(cos*v.X+sin*v.Y, -sin*v.X+cos*v.Y, v.Z);
            var corners=new List<Point3d>(8);
            foreach(double sx in new[]{-half,half})foreach(double sy in new[]{-half,half})foreach(double sz in new[]{-half,half})corners.Add(ToWorld(new(sx,sy,sz)));
            var bounds=new BoundingBox(
                new(corners.Min(p=>p.X),corners.Min(p=>p.Y),corners.Min(p=>p.Z)),
                new(corners.Max(p=>p.X),corners.Max(p=>p.Y),corners.Max(p=>p.Z)));
            var mesh=new Mesh{Bounds=bounds};
            mesh.Closest=(p,t)=>{
                var q=ToLocal(p); double[] v={q.X,q.Y,q.Z}, c=new double[3]; bool inside=true;
                for(int a=0;a<3;a++){c[a]=Math.Clamp(v[a],-half,half);inside&=v[a]>-half&&v[a]<half;}
                if(inside){double gap=double.PositiveInfinity;for(int a=0;a<3;a++)foreach(double f in new[]{-half,half})if(Math.Abs(v[a]-f)<gap){gap=Math.Abs(v[a]-f);c=(double[])v.Clone();c[a]=f;}}
                var near=ToWorld(new(c[0],c[1],c[2])); return near.DistanceTo(p)<=t?new MeshPoint(near):null;
            };
            mesh.Hits=line=>{
                var oL=ToLocal(line.From); var dL=DirToLocal(line.To-line.From);
                double[] o={oL.X,oL.Y,oL.Z}, d={dL.X,dL.Y,dL.Z}; double t0=0, t1=1;
                for(int a=0;a<3;a++){
                    if(Math.Abs(d[a])<1e-15){if(o[a]<-half||o[a]>half)return Array.Empty<Point3d>(); continue;}
                    double u=(-half-o[a])/d[a], v=(half-o[a])/d[a];
                    t0=Math.Max(t0,Math.Min(u,v)); t1=Math.Min(t1,Math.Max(u,v));
                }
                if(t0>t1)return Array.Empty<Point3d>();
                return new[]{t0,t1}.Where(t=>t>0&&t<1).Select(t=>line.From+t*(line.To-line.From)).ToArray();
            };
            bool Analytic(Point3d p, double tol){
                var q=ToLocal(p);
                double dx=Math.Max(Math.Abs(q.X)-half,0), dy=Math.Max(Math.Abs(q.Y)-half,0), dz=Math.Max(Math.Abs(q.Z)-half,0);
                return Math.Sqrt(dx*dx+dy*dy+dz*dz)<=tol;
            }
            return (mesh,bounds,Analytic);
        }
        test("containment and wall links preserve exact surface classification on a 30-degree rotated cube (#77)",()=>{
            foreach(double dx in new[]{.5,.25,.2,.1})foreach(double origin in new[]{0,.1,1000.1}){
                // Place Z faces on lattice planes (origin+3*dx .. origin+7*dx) and rotate 30 deg in XY.
                var center=new Point3d(origin+5*dx,origin+5*dx,origin+5*dx); double half=2*dx; double tol=dx*1e-5;
                var cube=RotatedBox(center,half,30.0);
                var solid=new List<int>(); int expected=0; int n=11;
                for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<n;k++){
                    var p=new Point3d(origin+i*dx,origin+j*dx,origin+k*dx);
                    bool want=cube.AnalyticContains(p,tol); bool got=MeshContainment.Contains(cube.Mesh,cube.Bounds,p,tol);
                    assert(got==want,$"30-deg cube mismatch at dx={dx} origin={origin} ({i},{j},{k}): got={got} want={want}");
                    if(want){expected++; solid.Add((i*n+j)*n+k);}
                }
                assert(expected>0,"30-deg rotated cube had zero solid nodes");
                // Both Z-aligned face planes (k=3 and k=7) must retain identical node counts despite rotation.
                int lowZ=solid.Count(idx=>idx%n==3), highZ=solid.Count(idx=>idx%n==7);
                assert(lowZ>0&&lowZ==highZ,$"30-deg cube dropped Z face layer at dx={dx} origin={origin}: low={lowZ} high={highZ}");
                var links=WallLinks.Build(new[]{cube.Mesh},new[]{n,n,n},solid,new(origin,origin,origin),new(dx,0,0),new(0,dx,0),new(0,0,dx),CancellationToken.None);
                assert(links.Count>0&&links.All(r=>{double q=r![2]!.GetValue<double>(); return q>0&&q<=1.0;}),"30-deg cube curved wall links out of bounds");
            }
            // Sub-tolerance shift of a 30-deg cube keeps both Z face layers; beyond-tolerance shift drops the high layer.
            var tolCube=RotatedBox(new(5,5,5-1e-6),2,30.0);
            int lowTol=0, highTol=0;
            for(int i=1;i<=9;i++)for(int j=1;j<=9;j++){
                if(MeshContainment.Contains(tolCube.Mesh,tolCube.Bounds,new(i,j,3),1e-5))lowTol++;
                if(MeshContainment.Contains(tolCube.Mesh,tolCube.Bounds,new(i,j,7),1e-5))highTol++;
            }
            assert(lowTol>0&&lowTol==highTol,$"30-deg cube sub-tolerance shift dropped high Z layer: low={lowTol} high={highTol}");
            var farCube=RotatedBox(new(5,5,5-1e-3),2,30.0);
            int highFar=0;
            for(int i=1;i<=9;i++)for(int j=1;j<=9;j++)
                if(MeshContainment.Contains(farCube.Mesh,farCube.Bounds,new(i,j,7),1e-5))highFar++;
            assert(highFar==0,"30-deg cube shifted beyond tolerance kept high Z face solid");
        });
        test("a node solid within the surface tolerance resolves its wall link",()=>{
            // The node at 1.75 lies 2.5e-7 outside the face, inside containment's dx*1e-5.
            double face=1.75-2.5e-7;var mesh=Box(new(1,1,1),new(face,face,face));var start=new Point3d(2,1.5,1.5);var segment=new Vector3d(-.25,0,0);
            assert(MeshContainment.Contains(mesh,new BoundingBox(new(1,1,1),new(face,face,face)),start+segment,.25*1e-5),"Tolerance case is not solid");
            assert(WallLinks.Fraction(mesh,start,segment)==1,"Solid node within the surface tolerance has no wall link");
            // Beyond the tolerance the node is fluid and the link stays a miss.
            mesh=Box(new(1,1,1),new(1.75-1e-3,1.75,1.75));
            assert(double.IsPositiveInfinity(WallLinks.Fraction(mesh,start,segment)),"A face beyond the tolerance became a wall");
        });
        test("wall fractions choose nearest valid intersection and preserve misses",()=>{
            var mesh=new Mesh();var start=new Point3d(0,0,0);var segment=new Vector3d(2,0,0);
            mesh.Hits=_=>new[]{new Point3d(1.5,0,0),new Point3d(.5,0,0),new Point3d(3,0,0),new Point3d(-1,0,0)};
            assert(WallLinks.Fraction(mesh,start,segment)==.25,"Nearest in-segment crossing not selected");
            Reject(()=>WallLinks.Fraction(mesh,start,new Vector3d(0,0,0)));
            Reject(()=>WallLinks.Fraction(mesh,new Point3d(double.NaN,0,0),segment));
            mesh.Hits=_=>Array.Empty<Point3d>();mesh.Closest=(p,t)=>new MeshPoint(p);
            assert(WallLinks.Fraction(mesh,start,segment)==1,"Exact endpoint fallback lost");
            mesh.Closest=(_,_)=>null;mesh.Bounds=new(new(10,10,10),new(11,11,11));
            assert(double.IsPositiveInfinity(WallLinks.Fraction(mesh,start,segment)),"Miss became invented wall");
        });
        test("triangle fallback resolves a seam only when endpoint is classified inside",()=>{
            var mesh=new Mesh();mesh.Vertices.Add(new(.25,-1,-1));mesh.Vertices.Add(new(.25,1,-1));mesh.Vertices.Add(new(.25,1,1));mesh.Vertices.Add(new(.25,-1,1));mesh.Faces.Add(new(0,1,2,3));
            mesh.Hits=line=>(line.To-line.From).Length>2?new[]{line.From+new Vector3d(.1,0,0)}:Array.Empty<Point3d>();
            assert(WallLinks.Fraction(mesh,new(0,0,0),new(1,0,0))==.25,"Quad seam fallback did not choose actual triangle crossing");
        });
        test("wall link assembly preserves D3Q19 order and clearance cancellation",()=>{
            var mesh=new Mesh{Hits=line=>new[]{line.From+.5*(line.To-line.From)}};
            var links=WallLinks.Build(new[]{mesh},new[]{5,5,5},new[]{62},new(0,0,0),new(1,0,0),new(0,1,0),new(0,0,1),CancellationToken.None);
            assert(links.Count==18&&links[0]![0]!.GetValue<int>()==1&&links[0]![1]!.GetValue<int>()==37&&links.All(r=>r![2]!.GetValue<double>()==.5),"Wrong direction/site/fraction mapping");
            Reject(()=>WallLinks.Build(new[]{mesh},new[]{5,5,5},new[]{0},new(0,0,0),new(1,0,0),new(0,1,0),new(0,0,1),CancellationToken.None));
            using var cancel=new CancellationTokenSource();cancel.Cancel();bool cancelled=false;
            try{WallLinks.Build(new[]{mesh},new[]{5,5,5},new[]{62},new(0,0,0),new(1,0,0),new(0,1,0),new(0,0,1),cancel.Token);}catch(OperationCanceledException){cancelled=true;}
            assert(cancelled,"Cancelled geometry work continued");
            mesh.Hits=line=>new[]{line.From+.25*(line.To-line.From)};
            var gapLinks=WallLinks.Build(new[]{mesh},new[]{9,9,9},new[]{2*81+4*9+4,4*81+4*9+4},new(0,0,0),new(1,0,0),new(0,1,0),new(0,0,1),CancellationToken.None);
            assert(gapLinks.Count==36&&gapLinks.All(r=>r![2]!.GetValue<double>()==.25),"One-cell gap links should emit geometric fractions for bounce-back fallback (#78)");
        });
        test("concave L-shape and midpoint overlapping boxes resolve curved links across dx (#78)",()=>{
            var lShape=new[]{Box(new(.33,.33,.33),new(.53,.73,.73)),Box(new(.33,.33,.33),new(.73,.53,.73))};
            var lBoxes=new[]{new BoundingBox(new(.33,.33,.33),new(.53,.73,.73)),new BoundingBox(new(.33,.33,.33),new(.73,.53,.73))};
            foreach(double dx in new[]{.1,.05,.025}){
                int n=(int)Math.Round(1.0/dx)+1;
                var solid=new List<int>();
                for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<n;k++){
                    var p=new Point3d(i*dx,j*dx,k*dx);
                    if(MeshContainment.Contains(lShape[0],lBoxes[0],p,dx*1e-5)||MeshContainment.Contains(lShape[1],lBoxes[1],p,dx*1e-5))
                        solid.Add((i*n+j)*n+k);
                }
                var links=WallLinks.Build(lShape,new[]{n,n,n},solid,new(0,0,0),new(dx,0,0),new(0,dx,0),new(0,0,dx),CancellationToken.None);
                assert(links.Count>0,"Concave L-shape produced no curved wall links at dx="+dx);
                assert(links.Any(r=>r![2]!.GetValue<double>()<.5),"Expected sub-half-cell concave links at dx="+dx);
            }
            // Two overlapping boxes with faces midway between nodes (rounding near 0.5).
            var midA=Box(new(.25,.25,.25),new(.55-1e-15,.65,.65));
            var midB=Box(new(.25,.25,.25),new(.65,.55-1e-15,.65));
            var midBoxA=new BoundingBox(new(.25,.25,.25),new(.55-1e-15,.65,.65));
            var midBoxB=new BoundingBox(new(.25,.25,.25),new(.65,.55-1e-15,.65));
            var midSolid=new List<int>();
            for(int i=0;i<10;i++)for(int j=0;j<10;j++)for(int k=0;k<10;k++){
                var p=new Point3d(i*.1,j*.1,k*.1);
                if(MeshContainment.Contains(midA,midBoxA,p,1e-6)||MeshContainment.Contains(midB,midBoxB,p,1e-6))
                    midSolid.Add((i*10+j)*10+k);
            }
            var midLinks=WallLinks.Build(new[]{midA,midB},new[]{10,10,10},midSolid,new(0,0,0),new(.1,0,0),new(0,.1,0),new(0,0,.1),CancellationToken.None);
            assert(midLinks.Count>0,"Midpoint overlapping boxes failed curved wall assembly");
        });
        test("wall assembly skips internal solid edges and rejects unresolved intersections",()=>{
            var mesh=new Mesh{Hits=line=>new[]{line.From+.5*(line.To-line.From)}};
            var links=WallLinks.Build(new[]{mesh},new[]{7,7,7},new[]{171,220},new(0,0,0),new(1,0,0),new(0,1,0),new(0,0,1),CancellationToken.None);
            assert(links.Count==34,"Internal solid edge emitted wall links");
            Reject(()=>WallLinks.Build(Array.Empty<Mesh>(),new[]{5,5,5},new[]{62},new(0,0,0),new(1,0,0),new(0,1,0),new(0,0,1),CancellationToken.None));
        });
        test("triangle fallback excludes crossings outside barycentric and segment bounds",()=>{
            foreach(var triangle in new[]{new[]{new Point3d(0,1,0),new Point3d(1,1,0),new Point3d(1,1,1)},new[]{new Point3d(.25,1,1),new Point3d(.25,2,1),new Point3d(.25,1,2)},new[]{new Point3d(.25,-1,1),new Point3d(.25,1,1),new Point3d(.25,0,2)},new[]{new Point3d(2,-1,-1),new Point3d(2,1,-1),new Point3d(2,0,1)}}){
                var mesh=new Mesh();foreach(var point in triangle)mesh.Vertices.Add(point);mesh.Faces.AddFace(0,1,2);
                mesh.Hits=line=>(line.To-line.From).Length>2?new[]{line.From+new Vector3d(.1,0,0)}:Array.Empty<Point3d>();
                assert(double.IsPositiveInfinity(WallLinks.Fraction(mesh,new(0,0,0),new(1,0,0))),"Outside triangle/segment became wall");
            }
        });
        test("surface meshing budgets tolerance and disposes input parts",()=>{
            var part=new Mesh();part.Vertices.Add(new(0,0,0));part.Vertices.Add(new(1,0,0));part.Vertices.Add(new(0,1,0));part.Faces.AddFace(0,1,2);
            MeshingParameters? parameters=null;Mesh.Factory=(b,p)=>{parameters=p;return new[]{part};};
            using var mesh=SurfaceMeshing.Create(new Brep(),1);
            assert(part.Disposed&&parameters!.Disposed&&parameters.Tolerance==.001&&parameters.MaximumEdgeLength==.5&&parameters.DoublePrecision,"Tolerance scaling or resource disposal changed");
            assert(mesh.Faces.Count==1&&!mesh.Disposed,"Result mesh was lost or disposed");
        });
        test("surface meshing rejects invalid inputs and disposes failed result",()=>{
            Reject(()=>SurfaceMeshing.Create(new Brep{IsSolid=false},1));Reject(()=>SurfaceMeshing.Create(new Brep(),0));
            var part=new Mesh{IsClosed=false};Mesh.Factory=(_,_)=>new[]{part};
            Reject(()=>SurfaceMeshing.Create(new Brep(),1));assert(part.Disposed&&Mesh.Created.Last().Disposed,"Failed meshing leaked result or part");
            part=new Mesh();part.Faces.ReportedCount=2_000_001;Mesh.Factory=(_,_)=>new[]{part};
            Reject(()=>SurfaceMeshing.Create(new Brep(),1));assert(part.Disposed&&Mesh.Created.Last().Disposed,"Oversized mesh leaked result or part");
            Mesh.Factory=(_,_)=>Array.Empty<Mesh>();
        });
    }
}
