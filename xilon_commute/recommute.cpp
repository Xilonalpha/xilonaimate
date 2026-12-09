#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <vector>
#include <stdexcept>
using namespace std;
using Z=__uint128_t;
constexpr int N=11, INF=100000;
constexpr Z U=Z(1)<<100;
struct Bounds {
 int d[12][12];
 Bounds(){for(int i=0;i<12;i++)for(int j=0;j<12;j++)d[i][j]=(i==j?0:INF);}
 // d[i][j] bounds L_j-L_i above.
 bool add(int i,int j,int w) {
  if(w>=d[i][j])return true;
  if(d[j][i]!=INF&&d[j][i]+w<0)return false;
  int pre[12],post[12];
  for(int x=0;x<12;x++){pre[x]=d[x][i];post[x]=d[j][x];}
  for(int x=0;x<12;x++)if(pre[x]!=INF)
   for(int y=0;y<12;y++)if(post[y]!=INF)d[x][y]=min(d[x][y],pre[x]+w+post[y]);
  return true;
 }
};
struct Node {map<unsigned,Z> term; Z low{},high{}; int weight{};};
int pc(Z a){return __builtin_popcountll(uint64_t(a))+__builtin_popcountll(uint64_t(a>>64));}
Z ceil_shift(Z a,int x){return x>=127?(a!=0):(a>>x)+((a&((Z(1)<<x)-1))!=0);}
struct Job{
 int a[12]{},b[12]{},rise[12]{},R[12]{},mul[12]{}; bool sortable[12]{};
 int ng[12]{}; bool tail[12]{};
 int cut=7,target=513; long visits=0,budget=150000;bool timed=false;
 bool use_geom=true;
 Node x[12];
 bool fresh(int i,const Bounds& D) {
  int w[12];for(int j=0;j<i;j++)w[j]=x[j].weight;
  for(int j=i;j<=N;j++){
   int q=b[j],p=a[j];
   w[j]=w[p]+w[q];
   if(rise[j]){
    int gap=p==q?(q==j-1?1:0):R[q]-R[p]-D.d[q][p+1];
    if(gap>=w[q])return false;
    w[j]-=gap+1;
   }
   if(w[j]<=0)return false;
  }
  return w[N]>=target;
 }
 int min_gap(int i,int source,const Bounds& D) {
  return max(0,R[i-1]-R[source]-D.d[i][source+1]);
 }
 int max_gap(int i,const Bounds& D) const {
  if(D.d[a[i]][i]==INF)return INF;
  return R[i-1]-R[a[i]]+D.d[a[i]][i];
 }
 Z downshift(Z c,int n) const {return n>=127?0:c>>n;}
 pair<Z,Z> range(int i,const Bounds& D) {
   Z upper=0,lower=0;
   for(auto [m,c]:x[i].term){
     int l=0,h=0;
     for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e);
       l+=max(mul[j],min_gap(j,a[j],D));h+=max_gap(j,D);
     }
     upper+=ceil_shift(c,l);lower+=downshift(c,h);
   }
   return {max(x[i].low,lower),min(x[i].high,upper)};
 }
 int leading_cap(int i,int p,int q,int gx,int gy,bool tail,const Bounds& D,int original) {
   int w0=x[p].weight+x[q].weight;
   int result=original;
   auto [a0,a1]=range(p,D);auto [b0,b1]=range(q,D);
   auto [c0,c1]=range(i-1,D);
   for(int K:{4,6,9,12,15,18}){
     int power=100-K;int hi_gap=tail?max_gap(i,D):gx;
     int ax=int(downshift(a0,power+hi_gap));
     int bx=int(downshift(a1,power+gx));
     int ay=int(downshift(b0,power+gy));
     int by=int(downshift(b1,power+gy));
     if(bx<ax||by<ay)return 0;
     if((1LL+bx-ax)*(1LL+by-ay)>96)continue;
     int lo=1<<(K+rise[i]),hi=2*lo-1;
     if(!rise[i])lo=max(lo,int(downshift(c0,power)));
     int best=-1;
     for(int a=ax;a<=bx;a++)for(int b=ay;b<=by;b++){
       int loss=__builtin_popcount(unsigned(a))+__builtin_popcount(unsigned(b));
       for(int c=0;c<=1;c++){
         int sum=a+b+c;
         if(sum<lo||sum>hi)continue;
         best=max(best,w0-loss-2*c+__builtin_popcount(unsigned(sum)));
       }
     }
     if(best<0)return 0;
     result=min(result,best);
   }
   return result;
 }
 bool greater(const map<unsigned,Z>& a0,const map<unsigned,Z>& b0,const Bounds& D) {
   using S=__int128_t;
   map<unsigned,S> coeff;
   for(auto [m,c]:a0)coeff[m]+=S(c);
   for(auto [m,c]:b0)coeff[m]-=S(c);
   S upper=0;
   for(auto [m,c]:coeff) {
    if(!c)continue;
    int space=0;
    for(unsigned e=m;e;e&=e-1){
     int k=__builtin_ctz(e);
     space += c>0?max(mul[k],min_gap(k,a[k],D)):max_gap(k,D);
    }
    upper += c>0?S(ceil_shift(Z(c),space)):-S(downshift(Z(-c),space));
   }
   return upper>0;
 }
 bool gap(Bounds& D,int i,int p,int g,bool tail){
  const int c=R[i-1]-R[p];
  // g <= R_(i-1)-R_p + L_i-L_p; implements the exact value or a tail minimum.
  if(!D.add(i,p,c-g))return false;
  // g >= R_(i-1)-R_p + L_i-L_(p+1), for an exact gap.
  if(!tail && !D.add(p+1,i,g-c))return false;
  return true;
 }
 Z times_cap(Z a,int power) {
   if(!a)return 0;
   if(power>102||a>((4*U)>>power))return 4*U;
   return a<<power;
 }
 struct Slice{int head,lo,hi;};
 static Slice slice(int prefix,int shift,int F){
   if(shift>F)return {0,0,1<<(F-1)};
   int r=prefix&((1<<shift)-1);
   return {prefix>>shift,r<<(F-shift),(r+1)<<(F-shift)};
 }
 bool joint(const Z l[],const Z h[],const int min_g[],const int max_g[],int K){
   int F=K+2,den=1<<F,start=1<<K,stop=2*start-1;
   vector<int> origin[12],minimum[12];
   int low[12],high[12];
   for(int i=0;i<=N;i++){
     low[i]=max(start,int(downshift(l[i],100-K)));
     high[i]=min(stop,int(downshift(h[i],100-K)));
     if(low[i]>high[i])return false;
     origin[i].assign(high[i]-low[i]+1,x[i].weight);
     minimum[i].resize(origin[i].size());
     for(int s=low[i];s<=high[i];s++)
       minimum[i][s-low[i]]=max(pc(s),i==N?target:1);
   }
   for(int pass=0;pass<3;pass++){
     for(int i=1;i<=N;i++){
       int p=a[i],q=b[i],r=rise[i],v=ng[i];
       auto &out=origin[i], &pa=origin[p], &pb=origin[q];
       if(!r){
         int minprev=low[i-1];
         auto &g=origin[i-1];
         while(minprev<=high[i-1]&&g[minprev-low[i-1]]<0)minprev++;
         if(minprev>high[i-1])return false;
         for(int s=low[i];s<minprev&&s<=high[i];s++)out[s-low[i]]=-1;
       }
       if(1LL*pa.size()*pb.size()>2200)continue;
       vector<int> support(out.size(),-1);
       for(int a0=0;a0<int(pa.size());a0++)if(pa[a0]>=0){
         int pfx=a0+low[p];
         for(int b0=0;b0<int(pb.size());b0++)if(pb[b0]>=0&& (p!=q||a0==b0)){
           Slice Y=slice(b0+low[q],v,F);
           for(int g=min(min_g[i],F+1);g<=min(max_g[i],F+1);g++){
             Slice X=slice(pfx,g,F);
             int cut=pc(X.head)+pc(Y.head);
             for(int c=0;c<=1;c++){
               if(c==0&&X.lo+Y.lo>=den)continue;
               if(c==1&&X.hi+Y.hi<=den)continue;
               int sum=X.head+Y.head+c,z=(sum>>r)-low[i];
               if(z<0||z>=int(out.size())||out[z]<0)continue;
               int cap=pa[a0]+pb[b0]-cut-2*c+pc(sum);
               support[z]=max(support[z],min(cap,out[z]));
             }
           }
         }
       }
       bool any=false;
       for(int j=0;j<int(out.size());j++){
         out[j]=(support[j]>=minimum[i][j]?support[j]:-1);any|=out[j]>=0;
       }
       if(!any)return false;
     }
     for(int i=N;i>=1;i--){
       int p=a[i],q=b[i],r=rise[i],v=ng[i];
       auto &out=origin[i], &pa=origin[p], &pb=origin[q];
       if(i==N)for(int &x:out)if(x<target)x=-1;
       if(none_of(out.begin(),out.end(),[](int k){return k>=0;}))return false;
       if(1LL*pa.size()*pb.size()>2200)continue;
       vector<int> sa(pa.size(),100000),sb(pb.size(),100000);
       for(int a0=0;a0<int(pa.size());a0++)if(pa[a0]>=0)for(int b0=0;b0<int(pb.size());b0++)
       if(pb[b0]>=0&&(p!=q||a0==b0)){
         Slice Y=slice(b0+low[q],v,F);
         for(int g=min(min_g[i],F+1);g<=min(max_g[i],F+1);g++){
           Slice X=slice(a0+low[p],g,F);
           for(int c=0;c<=1;c++){
             if(c==0&&X.lo+Y.lo>=den)continue;
             if(c==1&&X.hi+Y.hi<=den)continue;
             int sum=X.head+Y.head+c,z=(sum>>r)-low[i];
             if(z<0||z>=int(out.size())||out[z]<0)continue;
             int total=minimum[i][z]+pc(X.head)+pc(Y.head)+2*c-pc(sum);
             if(total>pa[a0]+pb[b0])continue;
             if(p==q){
               int v=max(1,(total+1)/2);sa[a0]=min(sa[a0],v);sb[b0]=min(sb[b0],v);
             }else{
               sa[a0]=min(sa[a0],max(1,total-pb[b0]));
               sb[b0]=min(sb[b0],max(1,total-pa[a0]));
             }
           }
         }
       }
       for(int j=0;j<int(pa.size());j++){
         minimum[p][j]=max(minimum[p][j],sa[j]);if(pa[j]<minimum[p][j])pa[j]=-1;
       }
       for(int j=0;j<int(pb.size());j++){
         minimum[q][j]=max(minimum[q][j],sb[j]);if(pb[j]<minimum[q][j])pb[j]=-1;
       }
       if(none_of(pa.begin(),pa.end(),[](int x){return x>=0;})||none_of(pb.begin(),pb.end(),[](int x){return x>=0;}))return false;
     }
   }
   return true;
 }
 struct Box {
   int xl,xu,wl,wu;
   bool ok()const{return xl<=xu&&wl<=wu;}
 };
 bool box_prefix(const Z lo[],const Z hi[],const int mn[],const int mx[],int K){
   constexpr int L=21,R=1<<L;
   const int B=1<<K,DEN=100-K-L;
   const Box empty{1,0,1,0};
   vector<Box> box[12];
   int start[12];
   auto unite=[&](Box &d,const Box& v){
     if(!v.ok())return;
     if(!d.ok()){d=v;return;}
     d={min(d.xl,v.xl),max(d.xu,v.xu),min(d.wl,v.wl),max(d.wu,v.wu)};
   };
   auto intersect=[](Box a,Box b){return Box{max(a.xl,b.xl),min(a.xu,b.xu),max(a.wl,b.wl),min(a.wu,b.wu)};};
   for(int i=0;i<=N;i++){
      start[i]=max(B,int(downshift(lo[i],100-K)));
      int end=min(2*B-1,int(downshift(hi[i],100-K)));
      if(start[i]>end)return false;
      for(int q=start[i];q<=end;q++){
        Z a=Z(q)<<(100-K),b=Z(q+1)<<(100-K);
        box[i].push_back({int(downshift(max(a,lo[i])-a,DEN)),int(ceil_shift(min(b,hi[i])-a,DEN)),
                         max(i==N?target:1,pc(q)),x[i].weight});
      }
   }
   auto nonempty=[&](int i){return any_of(box[i].begin(),box[i].end(),[](const Box& x){return x.ok();});};
   struct Part{int integer,lower,upper;int64_t shift;};
   auto part=[&](int prefix,int g,Box b){
     if(g>K+2)return Part{0,0,R/2,0};
     int mask=(1<<g)-1;
     int64_t k=int64_t(prefix&mask)*R;
     return Part{prefix>>g,int((k+b.xl)>>g),int((k+b.xu+mask)>>g),k};
   };
   for(int pass=0;pass<4;pass++)for(int rev=0;rev<2;rev++)for(int j=1;j<=N;j++){
     int i=rev?N+1-j:j,p=a[i],q=b[i],r=rise[i],gq=ng[i];
     auto &I=box[i],&A=box[p],&B0=box[q];
     if(!r){
        auto &P=box[i-1];
        int u=0;while(u<int(P.size())&&!P[u].ok())u++;
        if(u==int(P.size()))return false;
        int next=start[i-1]+u-start[i];
        for(int j=0;j<int(I.size())&&j<=next;j++){
           if(j<next)I[j]=empty;
           else I[j].xl=max(I[j].xl,P[u].xl);
        }
     }
     if(!nonempty(i))return false;
     if(A.size()*B0.size()>1300)continue;
     vector<Box> AA(A.size(),empty),BB(B0.size(),empty),II(I.size(),empty);
     for(int s=0;s<int(A.size());s++)if(A[s].ok())for(int t=0;t<int(B0.size());t++)
     if(B0[t].ok()&&(p!=q||s==t)){
       auto Y=part(t+start[q],gq,B0[t]);
       int g0=min(mn[i],K+3),g1=min(mx[i],K+3);
       for(int g=g0;g<=g1;g++){
         auto X=part(s+start[p],g,A[s]);
         int c0=X.lower+Y.lower>=R?1:0,c1=(X.upper+Y.upper>=R)?1:0;
         for(int c=c0;c<=c1;c++){
           int sum=X.integer+Y.integer+c,u=(sum>>r)-start[i];
           if(u<0||u>=int(I.size())||!I[u].ok())continue;
           int eps=((sum&((1<<r)-1))-c)*R;
           int loss=pc(X.integer)+pc(Y.integer)+2*c-pc(sum);
           Box Z0=intersect(I[u],{max(0,X.lower+Y.lower+eps)>>r,
                                (X.upper+Y.upper+eps+r)>>r,1,A[s].wu+B0[t].wu-loss});
           if(!Z0.ok())continue;
           if(!rev){unite(II[u],Z0);continue;}
           int zlo=(Z0.xl<<r)-eps,zhi=(Z0.xu<<r)-eps;
           auto back=[&](int g0,Part P,int l0,int h0,int wl,int wu){
             if(g0>K+2)return Box{0,R,wl,wu};
             int64_t l=int64_t(l0)*(int64_t(1)<<g0)-P.shift,h=int64_t(h0)*(int64_t(1)<<g0)-P.shift;
             if(l>R||h<0)return empty;
             return Box{int(max<int64_t>(0,l)),int(min<int64_t>(R,h)),wl,wu};
           };
           int needed=Z0.wl+loss;
           int wa=p==q?max(1,(needed+1)/2):max(1,needed-B0[t].wu);
           int wb=p==q?wa:max(1,needed-A[s].wu);
           Box U0=intersect(A[s],back(g,X,zlo-Y.upper,zhi-Y.lower,wa,A[s].wu));
           Box V0=intersect(B0[t],back(gq,Y,zlo-X.upper,zhi-X.lower,wb,B0[t].wu));
           if(p==q){U0=intersect(U0,V0);V0=U0;}
           if(U0.ok()&&V0.ok()){unite(AA[s],U0);unite(BB[t],V0);}
         }
       }
     }
     if(rev){
        if(p==q){for(int j=0;j<int(AA.size());j++)AA[j]=intersect(AA[j],BB[j]);A.swap(AA);}
        else {A.swap(AA);B0.swap(BB);}
        if(!nonempty(p)||!nonempty(q))return false;
     }else{
        I.swap(II);if(!nonempty(i))return false;
     }
   }
   return nonempty(N);
 }
 bool contract(int end,const Bounds& input){
   Bounds D=input;
   Z l[12]{},h[12]{};
   int lm[12]{},um[12]{};
   for(int i=0;i<=end;i++){
     auto [lo,hi]=range(i,D);
     l[i]=lo;h[i]=hi;
     if(i){
       lm[i]=tail[i]?max(mul[i],min_gap(i,a[i],D)):mul[i];
       um[i]=tail[i]?max_gap(i,D):mul[i];
       if(lm[i]>um[i])return false;
     }
   }
   auto consistent=[&](int i){return l[i]<=h[i]&&l[i]<2*U;};
   for(int sweep=0;sweep<5;sweep++){
     for(int d=0;d<2;d++)for(int k=1;k<=end;k++){
       int i=d?end+1-k:k, p=a[i],q=b[i],r=rise[i],v=ng[i];
       Z aLo=downshift(l[p],um[i]),aHi=ceil_shift(h[p],lm[i]);
       Z bLo=downshift(l[q],v),bHi=ceil_shift(h[q],v);
       l[i]=max(l[i],(aLo+bLo)>>r);
       h[i]=min(h[i],ceil_shift(aHi+bHi,r));
       if(!r){
        if(h[i]<=l[i-1])return false;
        l[i]=max(l[i],l[i-1]);h[i-1]=min(h[i-1],h[i]);
       }
       Z need=l[i]<<r, ceiling=h[i]<<r;
       if(ceiling<aLo||ceiling<bLo)return false;
       if(need>bHi)l[p]=max(l[p],times_cap(need-bHi,lm[i]));
       if(need>aHi)l[q]=max(l[q],times_cap(need-aHi,v));
       h[p]=min(h[p],times_cap(ceiling-bLo,um[i]));
       h[q]=min(h[q],times_cap(ceiling-aLo,v));
       if(tail[i]){
         auto msb=[](Z z){return z>>64?127-__builtin_clzll(uint64_t(z>>64)):63-__builtin_clzll(uint64_t(z));};
         if(need>bHi&&h[p]>0){
           Z delta=need-bHi;
           int poss=msb(h[p])-msb(delta)+1;
           if(poss<lm[i])return false;
           um[i]=min(um[i],poss);
         }
         if(ceiling<=bLo)return false;
         if(l[p]>ceiling-bLo){
           int req=msb(l[p])-msb(ceiling-bLo);
           lm[i]=max(lm[i],req);
         }
         if(lm[i]>um[i])return false;
         int c=R[i-1]-R[p];
         if(!D.add(i,p,c-lm[i]))return false;
         if(um[i]!=INF&&!D.add(p+1,i,um[i]-c))return false;
         lm[i]=max(lm[i],min_gap(i,p,D));
         um[i]=min(um[i],max_gap(i,D));
         if(lm[i]>um[i])return false;
       }
       if(!consistent(i)||!consistent(p)||!consistent(q)||!consistent(i-1))return false;
     }
   }
   // Collapse tail factors proved fixed by the contracted intervals.
   for(int i=1;i<=end;i++){
     map<unsigned,Z> folded;
     for(auto [m,c]:x[i].term){
       int shift=0;unsigned gone=0;
       for(unsigned e=m;e;e&=e-1){
         int j=__builtin_ctz(e);
         if(lm[j]==um[j]&&lm[j]<=23){shift+=lm[j];gone|=1u<<j;}
       }
       if(shift>=127||((c>>shift)<<shift)!=c){shift=0;gone=0;}
       folded[m^gone]+=c>>shift;
     }
     int w=0;Z lo=0,hi=0;
     for(auto [m,c]:folded){
       w+=pc(c);int low=0,high=0;
       for(unsigned e=m;e;e&=e-1){int j=__builtin_ctz(e);low+=lm[j];high+=um[j];}
       lo+=downshift(c,high);hi+=ceil_shift(c,low);
     }
     if(i==end&&w<target)return false;
     l[i]=max(l[i],lo);h[i]=min(h[i],hi);
     if(!consistent(i))return false;
   }
   int w[12]{1};
   for(int i=1;i<=end;i++){
     int p=a[i],q=b[i],v=ng[i],r=rise[i];
     int raw=w[p]+w[q];
     w[i]=min(raw,x[i].weight);
     for(int K:{4,6,9,12,15,18,21}){
       int scale=100-K;int ax=int(downshift(l[p],scale+um[i])), ay=int(downshift(l[q],scale+v));
       int bx=int(downshift(h[p],scale+lm[i])), by=int(downshift(h[q],scale+v));
       if(bx<ax||by<ay)return false;
       if((1LL+bx-ax)*(1LL+by-ay)>128)continue;
       int lo=max(1<<(K+r), int(downshift(l[i]<<r,scale)));
       if(!r)lo=max(lo,int(downshift(l[i-1],scale)));
       int hi=min((2<<(K+r))-1,int(downshift(h[i]<<r,scale)));
       int best=-100;
       for(int a=ax;a<=bx;a++)for(int b=ay;b<=by;b++){
        int cost=__builtin_popcount(unsigned(a))+__builtin_popcount(unsigned(b));
        for(int c=0;c<=1;c++){
         int sum=a+b+c;
         if(sum<lo||sum>hi)continue;
         best=max(best,raw-cost-2*c+__builtin_popcount(unsigned(sum)));
        }
       }
       if(best<0)return false;
       w[i]=min(w[i],best);
     }
     if(w[i]<=0)return false;
   }
   for(int i=end+1;i<=N;i++)w[i]=w[a[i]]+w[b[i]];
   if(w[N]<target)return false;
   if(end==N){
      for(int K:{6,9,12})if(!joint(l,h,lm,um,K))return false;
      for(int K:{5,7,9,11})if(!box_prefix(l,h,lm,um,K))return false;
   }
   return true;
 }
 bool inc(int i,const Bounds& initial) {
  if(!fresh(i,initial))return false;
  if(i>N)return contract(N,initial);
  if(++visits>budget){timed=true;return true;}
  int p=a[i],q=b[i],r=rise[i];
  const int min_new=q==i-1?0:min_gap(i,q,initial);
  const int max_new=q==i-1||r?0:1;
  for(int gn=min_new;gn<=max_new;gn++){
   Bounds prefix=initial;
   if(!gap(prefix,i,q,gn,false))continue;
   if(q!=i-1&&gn==0&&x[q].low>=x[i-1].high)continue;
   int mn=max(gn,min_gap(i,p,prefix));
   if(p==q&&q==i-1)mn=max(mn,1);
   if(sortable[i])mn=max(mn,mul[i-1]);
   for(int go=mn;go<=max(mn,cut);go++){
    bool tail=go>=cut;int relative=go-gn;
    bool carry=r||gn;
    if(carry&&relative>=x[q].weight)break;
    if(!tail&&go==gn&&p<q&&x[p].low>=x[q].high)continue;
    Z news=ceil_shift(x[q].high,gn+r)+ceil_shift(x[p].high,go+r);
    if(news<U||(!r&&news<=x[i-1].low))break;
    Bounds D=prefix;
    if(!gap(D,i,p,go,tail))continue;
    // A later operand can require additional doublings that raise a prior
    // tail minimum. Check earlier normalized values again on that branch.
    bool prior_ok=true;
    for(int q0=1;q0<i&&prior_ok;q0++){
     Z upper=0;bool changed=false;
     for(auto [m,c]:x[q0].term){
      int shift=0;
      for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e), z=max(mul[j],min_gap(j,a[j],D));
       changed |= z>mul[j]; shift+=z;
      }
      upper+=ceil_shift(c,shift);
     }
     if(changed&&(upper<U||(!rise[q0]&&upper<=x[q0-1].low)))prior_ok=false;
    }
    if(!prior_ok)continue;
    mul[i]=go;ng[i]=gn;this->tail[i]=tail;
    if(q!=i-1&&gn==0&&!greater(x[i-1].term,x[q].term,D))continue;
    if(!tail&&go==gn&&p<q&&!greater(x[q].term,x[p].term,D))continue;
    Node& z=x[i];z.term.clear();
    auto add=[&](const Node& v,int shift,unsigned flag){for(auto [m,c]:v.term){
      if(((c>>shift)<<shift)!=c)throw logic_error("inexact coefficient");
      z.term[m|flag]+=c>>shift;
    }};
    add(x[q],gn+r,0);
    add(x[p],r+(tail?0:go),tail?(1u<<i):0);
    if(!r&&q!=i-1&&!greater(z.term,x[i-1].term,D))continue;
    z.weight=0;z.high=0;z.low=0;
    for(auto [m,c]:z.term){
      z.weight+=pc(c);
      int lo_shift=0;
      for(unsigned e=m;e;e&=e-1)lo_shift+=max_gap(__builtin_ctz(e),D);
      z.low+=downshift(c,lo_shift);
      int shift=0;
      for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e);
       shift+=max(mul[j],min_gap(j,a[j],D));
      }
      z.high+=ceil_shift(c,shift);
    }
    const int cap=p==q&&go==gn&&!tail?x[q].weight:x[q].weight+x[p].weight-(carry?relative+1:0);
    z.weight=min(z.weight,cap);
    z.weight=leading_cap(i,p,q,go,gn,tail,D,z.weight);
    if(z.weight<=0||z.low>=2*U||z.high<U)continue;
    if(z.weight<=101)z.high=min(z.high,2*U-(U>>(z.weight-1)));
    z.low=max(z.low,U);
    if(z.high<z.low||(!r&&z.high<=x[i-1].low))continue;
    if(inc(i+1,D))return true;
   }
  }
  return false;
 }
};
int main(int argc,char** argv){
 int id, first;
 while(cin>>id>>first){
   Job j;
   if(argc>1)j.cut=stoi(argv[1]);
   if(argc>2)j.budget=stol(argv[2]);
   if(argc>3)j.target=stoi(argv[3]);
   if(j.cut<2||j.cut>9||first<1||first>=N)throw invalid_argument("bounds");
   j.rise[first]=j.rise[N]=1;
   Bounds D;bool legal=true;
   for(int i=1;i<=N;i++){
      cin>>j.a[i]>>j.b[i];if(j.a[i]>j.b[i])swap(j.a[i],j.b[i]);
      if(j.a[i]<0||j.b[i]>=i)throw invalid_argument("DAG");
      j.R[i]=j.R[i-1]+j.rise[i];
      legal &= D.add(i,i-1,0); // L is nondecreasing
      if(j.b[i]!=i-1)legal &= D.add(i-1,i,0); // a non-latest addition immediately follows a reduced one
   }
   for(int i=1,z;i<=N;i++)cin>>z;
   int last[12]{};
   for(int i=1;i<=N;i++){last[j.a[i]]=i;last[j.b[i]]=i;}
   for(int i=2;i<=N;i++)j.sortable[i]=
      j.a[i]==i-1&&j.b[i]==i-1&&j.a[i-1]==i-2&&j.b[i-1]==i-2&&
      !j.rise[i]&&!j.rise[i-1]&&last[i-2]==i-1&&last[i-1]==i; // no prefix bounds from earlier stages
   j.x[0].term[0]=U;j.x[0].low=j.x[0].high=U;j.x[0].weight=1;
   int out=!legal||!j.inc(1,D);
   cout<<id<<' '<<out<<' '<<j.visits<<' '<<j.timed<<endl;
 }
}
