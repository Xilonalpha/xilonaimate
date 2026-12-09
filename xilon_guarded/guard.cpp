#include <algorithm>
#include <array>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <cstdint>
using namespace std;
using Z=__uint128_t;
constexpr int N=11, NA=-1000000;
constexpr Z U=Z(1)<<105;
using Poly=vector<pair<unsigned,Z>>;
struct Matrix {
 array<array<int,12>,12> M;
 Matrix(){for(int k=0;k<12;k++){M[k].fill(NA);M[k][k]=0;}}
 bool at_least(int a,int b,int v) {
  if(v<=M[a][b])return true;
  if(M[b][a]!=NA&&M[b][a]+v>0)return false;
  auto finish=M[b];
  for(int x=0;x<12;x++){
   if(M[x][a]==NA)continue;
   const int origin=M[x][a]+v;
   for(int y=0;y<12;y++)if(finish[y]!=NA)M[x][y]=max(M[x][y],origin+finish[y]);
  }
  return true;
 }
};
struct Expr {Poly P; Z lo=0,hi=0; int H=0;};
Z ceiling(Z z,int k){if(k>=127)return z!=0;return (z>>k)+((z-((z>>k)<<k))!=0);}
int count(Z z){return __builtin_popcountll(uint64_t(z))+__builtin_popcountll(uint64_t(z>>64));}
struct Run {
 int p[12]{},q[12]{},r[12]{},amin[12]{},newer_gap[12]{}; bool sortable[12]{}, guarded[12]{}; int anchor=0; bool tail[12]{};
 int K=7,T=513;
 long use=0,cap=300000;
 bool over=false;
 Expr x[12];
 bool impose(Matrix& G,int i,int source,int level,bool symbolic){
   if(!G.at_least(source,i,level+r[source]))return false;
   return symbolic||G.at_least(i,source+1,-level);
 }
 Z evaluate(const Poly& P,const Matrix& G)const{
   Z answer=0;
   for(auto [mask,c]:P){
     int shift=0;
     while(mask){
      auto j=__builtin_ctz(mask);mask&=mask-1;
      shift+=max(amin[j],G.M[p[j]+1][j]);
     }
     answer+=ceiling(c,shift);
   }
   return answer;
 }
 pair<Z,Z> range(int i,const Matrix& D) const {
   Z upper=0,lower=0;
   for(auto [m,c]:x[i].P){
     int l=0,h=0;
     for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e);
       l+=max(amin[j],D.M[p[j]+1][j]);
       h+=(D.M[j][p[j]]==NA?1000000:-D.M[j][p[j]]-r[p[j]]);
     }
     upper+=ceiling(c,l);lower+=h>=127?0:c>>h;
   }
   return {max(x[i].lo,lower),min(x[i].hi,upper)};
 }
 int leading_bound(int i,int h,int g,bool tail,const Matrix& D,int prior)const{
   int a=p[i],b=q[i],best=prior;
   int sup_g=tail?(D.M[i][a]==NA?1000000:-D.M[i][a]-r[a]):g;
   auto floorbits=[](Z z,int pos){return pos>=127?0:int(z>>pos);};
   auto [a0,a1]=range(a,D);
   auto [b0,b1]=range(b,D);
   auto [c0,c1]=range(i-1,D);
   for(int bits: {18,15,12,9,6,4}){
     int scale=105-bits;
     const int l1=floorbits(a0,scale+sup_g),h1=floorbits(a1,scale+g);
     const int l2=floorbits(b0,scale+h),h2=floorbits(b1,scale+h);
     if(l1>h1||l2>h2)return 0;
     long long width=(1LL+h1-l1)*(1LL+h2-l2);
     if(width>96)continue;
     int gain=-1000;
     int lower=1<<(bits+r[i]),upper=2*lower;
     if(!r[i])lower=max(lower,floorbits(c0,scale));
     for(int carry=0;carry<=1;carry++){
       for(int a1=l1;a1<=h1;a1++){
         for(int b1=max(l2,lower-a1-carry);b1<=min(h2,upper-1-a1-carry);b1++){
           int value=count(unsigned(a1+b1+carry))-count(unsigned(a1))-count(unsigned(b1));
           gain=max(gain,value-2*carry);
         }
       }
     }
     if(gain==-1000)return 0;
     best=min(best,x[a].H+x[b].H+gain);
   }
   return best;
 }
 bool need(int i,const Matrix& G)const{
   int h[12]{};
   for(int k=0;k<i;k++)h[k]=x[k].H;
   for(int j=i;j<=N;j++){
     h[j]=h[p[j]]+h[q[j]];
     if(!r[j])continue;
     int s=p[j]==q[j]?(q[j]==j-1?1:0):G.M[p[j]+1][q[j]]+r[q[j]];
     if(h[q[j]]<=s)return false;
     h[j]-=1+s;
   }
   return h[N]>=T;
 }
 Z floor2(Z z,int g)const{return g>=127?0:z>>g;}
 Z expand(Z z,int g)const{
   if(z==0)return 0;
   if(g>=109||z>((4*U)>>g))return 4*U;
   return z<<g;
 }
 struct Prefix {int minw,maxw;};
 struct Arc {int a,b,c,loss;};
 bool prefix_fixpoint(const array<Z,12>& lo,const array<Z,12>& hi,
                      const int minimum[],const int maximum[],int K){
   int F=K+3,base=1<<K,DEN=1<<F;
   int offset[12];
   vector<Prefix> v[12];vector<Arc> arc[12];
   bool complete[12]{};
   struct Parts{int above,left,right;};
   auto parts=[&](int code,int gap)->Parts{
     if(gap>K+2)return {0,0,DEN/2};
     int mask=(1<<gap)-1;
     int l=(code&mask)<<(F-gap);
     return {code>>gap,l,l+(1<<(F-gap))};
   };
   for(int i=0;i<=N;i++){
      offset[i]=max(base,int(floor2(lo[i],105-K)));
      int ceil=min(2*base-1,int(floor2(hi[i],105-K)));
      if(offset[i]>ceil)return false;
      for(int j=offset[i];j<=ceil;j++)v[i].push_back({max(count(unsigned(j)),i==N?T:1),x[i].H});
   }
   for(int i=1;i<=N;i++){
     int p0=p[i],q0=q[i];
     if(v[p0].size()*v[q0].size()>2200)continue;
     complete[i]=true;
     for(int b0=0;b0<int(v[q0].size());b0++){
       Parts py=parts(b0+offset[q0],newer_gap[i]);
       for(int a0=0;a0<int(v[p0].size());a0++){
         if(p0==q0&&a0!=b0)continue;
         for(int g=min(minimum[i],K+3);g<=min(maximum[i],K+3);g++){
           Parts px=parts(a0+offset[p0],g);
           for(int c=0;c<=1;c++){
             if(!c&&px.left+py.left>=DEN)continue;
             if(c&&px.right+py.right<=DEN)continue;
             int sum=px.above+py.above+c;
             int next=(sum>>r[i])-offset[i];
             if(next<0||next>=int(v[i].size()))continue;
             int cost=count(unsigned(px.above))+count(unsigned(py.above))+2*c-count(unsigned(sum));
             arc[i].push_back({a0,b0,next,cost});
           }
         }
       }
     }
   }
   auto live=[](const Prefix& a){return a.minw<=a.maxw;};
   auto viable=[&](int i){return any_of(v[i].begin(),v[i].end(),live);};
   for(int sweep=0;sweep<3;sweep++){
     for(int i=1;i<=N;i++){
       if(!r[i]){
         auto it=find_if(v[i-1].begin(),v[i-1].end(),live);
         if(it==v[i-1].end())return false;
         int low=offset[i-1]+int(it-v[i-1].begin())-offset[i];
         for(int c=0;c<int(v[i].size())&&c<low;c++)v[i][c].maxw=-1;
       }
       if(!complete[i])continue;
       auto &p0=v[p[i]],&q0=v[q[i]],&out=v[i];
       vector<int> upper(out.size(),-1);
       for(const Arc& t:arc[i])if(live(p0[t.a])&&live(q0[t.b])&&live(out[t.c]))
        upper[t.c]=max(upper[t.c],p0[t.a].maxw+q0[t.b].maxw-t.loss);
       for(int j=0;j<int(out.size());j++)out[j].maxw=min(out[j].maxw,upper[j]);
       if(!viable(i))return false;
     }
     for(int i=N;i>=1;i--){
       if(!r[i]){
         auto it=find_if(v[i].rbegin(),v[i].rend(),live);
         if(it==v[i].rend())return false;
         int hi=offset[i]+int(it.base()-v[i].begin())-1-offset[i-1];
         auto &prev=v[i-1];
         for(int j=max(0,hi+1);j<int(prev.size());j++)prev[j].maxw=-1;
         if(!viable(i-1))return false;
       }
       if(!complete[i])continue;
       auto &p0=v[p[i]],&q0=v[q[i]],&out=v[i];
       vector<int> la(p0.size(),100000),lb(q0.size(),100000);
       for(const Arc& t:arc[i])if(live(p0[t.a])&&live(q0[t.b])&&live(out[t.c])){
         const int a1=p0[t.a].maxw,b1=q0[t.b].maxw;
         int req=out[t.c].minw+t.loss;
         if(a1+b1<req)continue;
         if(p[i]==q[i]){
           int mn=max(1,(req+1)/2);la[t.a]=min(la[t.a],mn);lb[t.b]=min(lb[t.b],mn);
         }else{
           la[t.a]=min(la[t.a],max(1,req-b1));lb[t.b]=min(lb[t.b],max(1,req-a1));
         }
       }
       for(int j=0;j<int(p0.size());j++)p0[j].minw=max(p0[j].minw,la[j]);
       for(int j=0;j<int(q0.size());j++)q0[j].minw=max(q0[j].minw,lb[j]);
       if(!viable(p[i])||!viable(q[i]))return false;
     }
   }
   return viable(N);
 }
 struct FractionState {int64_t low,high;int lowerW,upperW;};
 struct FractionArc {int p,q,i,g,h,c,loss,extra;};
 bool joint_fraction(const array<Z,12>& lo,const array<Z,12>& hi,
                    const int min_g[],const int max_g[],int K){
   constexpr int gridbits=19;
   constexpr int64_t G=int64_t(1)<<gridbits;
   int size=1<<K, offset[12];
   vector<FractionState> state[12];
   vector<FractionArc> arcs[12];
   bool tiled[12]{};
   Z quantum=U>>K;
   auto valid=[](const FractionState& s){return s.low<=s.high&&s.lowerW<=s.upperW;};
   auto empty=[](){return FractionState{1,0,1,0};};
   auto meet=[](FractionState a,const FractionState& b){
     return FractionState{max(a.low,b.low),min(a.high,b.high),
                          max(a.lowerW,b.lowerW),min(a.upperW,b.upperW)};
   };
   auto join=[&](FractionState& a,FractionState b){
     if(!valid(b))return;
     if(!valid(a)){a=b;return;}
     a={min(a.low,b.low),max(a.high,b.high),min(a.lowerW,b.lowerW),max(a.upperW,b.upperW)};
   };
   for(int i=0;i<=N;i++){
      offset[i]=max(size,int(floor2(lo[i],105-K)));
      int end=min(2*size-1,int(floor2(hi[i],105-K)));
      if(offset[i]>end)return false;
      for(int pfx=offset[i];pfx<=end;pfx++){
        Z start=quantum*pfx;
        Z a=max(start,lo[i])-start;
        Z b=min(start+quantum,hi[i])-start;
        state[i].push_back({int64_t(floor2(a,105-K-gridbits)),
                           int64_t(ceiling(b,105-K-gridbits)),
                           max(count(unsigned(pfx)),i==N?T:1),x[i].H});
      }
   }
   auto head=[&](int pfx,int g){return g>K+2?0:pfx>>g;};
   for(int i=1;i<=N;i++){
      int pi=p[i],qi=q[i],h=newer_gap[i];
      if(state[pi].size()*state[qi].size()>1300)continue;
      tiled[i]=true;
      for(int a=0;a<int(state[pi].size());a++)for(int b=0;b<int(state[qi].size());b++){
        if(pi==qi&&a!=b)continue;
        int hb=head(b+offset[qi],h);
        for(int g=min(min_g[i],K+3);g<=min(max_g[i],K+3);g++){
          int ha=head(a+offset[pi],g);
          for(int c=0;c<=1;c++){
            int S=ha+hb+c,z=(S>>r[i])-offset[i];
            if(z<0||z>=int(state[i].size()))continue;
            int loss=count(unsigned(ha))+count(unsigned(hb))+2*c-count(unsigned(S));
            arcs[i].push_back({a,b,z,g,h,c,loss,S&((1<<r[i])-1)});
          }
        }
      }
   }
   auto left=[&](int c,int d){return d>K+2?0:(c&((1<<d)-1));};
   auto shift=[&](int prefix,int gap,const FractionState& v)->pair<int64_t,int64_t>{
     if(gap>K+2)return {0,G/2};
     int64_t start=left(prefix,gap)*G;
     return {(start+v.low)>>gap,(start+v.high+((int64_t(1)<<gap)-1))>>gap};
   };
   auto inverse=[&](int prefix,int gap,int64_t l,int64_t h)->pair<int64_t,int64_t>{
     if(gap>K+2)return {0,G};
     int64_t start=left(prefix,gap)*G;
     return {max(int64_t(0),l*(int64_t(1)<<gap)-start),
             min(G,h*(int64_t(1)<<gap)-start)};
   };
   auto viable=[&](int i){return any_of(state[i].begin(),state[i].end(),valid);};
   for(int sweep=0;sweep<4;sweep++){
     for(int direction=0;direction<2;direction++)for(int c0=1;c0<=N;c0++){
       int i=direction?N+1-c0:c0;
       auto &out=state[i],&pa=state[p[i]],&pb=state[q[i]];
       if(!r[i]){
         auto &prev=state[i-1];
         auto m=find_if(prev.begin(),prev.end(),valid);
         if(m==prev.end())return false;
         int pp=offset[i-1]+int(m-prev.begin());
         for(int j=0;j<int(out.size())&&j+offset[i]<=pp;j++){
           if(j+offset[i]<pp)out[j]=empty();
           else out[j].low=max(out[j].low,m->low);
         }
       }
       if(!tiled[i]){if(!viable(i))return false;continue;}
       vector<FractionState> ao(pa.size(),empty()),bo(pb.size(),empty()),co(out.size(),empty());
       for(const FractionArc& t:arcs[i]){
         const auto &a=pa[t.p],&b=pb[t.q],&z=out[t.i];
         if(!valid(a)||!valid(b)||!valid(z))continue;
         auto [xa,xb]=shift(t.p+offset[p[i]],t.g,a);
         auto [ya,yb]=shift(t.q+offset[q[i]],t.h,b);
         if(t.c==0&&xa+ya>=G)continue;
         if(t.c==1&&xb+yb<G)continue;
         int64_t offsetSum=(t.extra-t.c)*G;
         int64_t rawlo=xa+ya+offsetSum,rawhi=xb+yb+offsetSum;
         FractionState v=meet(z,{max(int64_t(0),rawlo)>>r[i],
                              (rawhi+r[i])>>r[i],1,a.upperW+b.upperW-t.loss});
         if(!valid(v))continue;
         if(!direction){join(co[t.i],v);continue;}
         int64_t lower=(v.low<<r[i])-offsetSum,upper=(v.high<<r[i])-offsetSum;
         int req=v.lowerW+t.loss;
         auto [al,ah]=inverse(t.p+offset[p[i]],t.g,lower-yb,upper-ya);
         auto [bl,bh]=inverse(t.q+offset[q[i]],t.h,lower-xb,upper-xa);
         int needA=p[i]==q[i]?max(1,(req+1)/2):max(1,req-b.upperW);
         int needB=p[i]==q[i]?needA:max(1,req-a.upperW);
         FractionState uu=meet(a,{al,ah,needA,a.upperW}),vv=meet(b,{bl,bh,needB,b.upperW});
         if(p[i]==q[i]){uu=meet(uu,vv);vv=uu;}
         if(valid(uu)&&valid(vv)){join(ao[t.p],uu);join(bo[t.q],vv);}
       }
       if(!direction){
         out.swap(co);if(!viable(i))return false;
       }else{
         if(p[i]==q[i]){
           for(int j=0;j<int(ao.size());j++)ao[j]=meet(ao[j],bo[j]);
           pa.swap(ao);
         }else {pa.swap(ao);pb.swap(bo);}
         if(!viable(p[i])||!viable(q[i]))return false;
       }
     }
   }
   return viable(N);
 }
 bool guard_consistent(const Matrix& D,const int lo[],const int hi[]) {
   const int BIG=1000000;
   auto ub=[&](int a,int b){return D.M[b][a]==NA?BIG:-D.M[b][a];};
   auto sum=[&](int x,int y){return x==BIG||y==BIG?BIG:x+y;};
   for(int i=2;i<=N;i++)if(guarded[i]&&lo[i-1]>hi[i]){
     const int old=i-2;
     bool could=false;
     int dcap=sum(ub(old,old+1),ub(i,i-1));
     if(dcap!=BIG)dcap+=r[i-1]-r[old];
     for(int k=i+1;k<=N&&!could;k++)if(p[k]==old||q[k]==old){
       int g=q[k]==old?newer_gap[k]:lo[k];
       int s=min(sum(ub(i,k),ub(old,i-1)),sum(ub(old,k),ub(i,i-1)));
       if(s!=BIG)s+=r[i-1]-r[old]-g;
       if(min(s,dcap)>0)could=true;
     }
     if(!could)return false;
   }
   return true;
 }
 bool solve_contract(const Matrix& base){
   Matrix D=base;
   array<Z,12> lo{},hi{};
   int amin0[12]{},amax[12]{};
   auto maximum=[&](int i){return D.M[i][p[i]]==NA?1000000:-D.M[i][p[i]]-r[p[i]];};
   for(int i=0;i<=N;i++){
     auto bounds=range(i,D);lo[i]=bounds.first;hi[i]=bounds.second;
     if(i){amin0[i]=tail[i]?max(amin[i],D.M[p[i]+1][i]):amin[i];amax[i]=tail[i]?maximum(i):amin[i];}
   }
   for(int pass=0;pass<10;pass++)for(int k=1;k<=N;k++){
     int i=pass&1?N+1-k:k,a=p[i],b=q[i],gn=newer_gap[i];
     if(amin0[i]>amax[i]||lo[a]>hi[a]||lo[b]>hi[b])return false;
     const Z l1=floor2(lo[a],amax[i]),u1=ceiling(hi[a],amin0[i]),
             l2=floor2(lo[b],gn),u2=ceiling(hi[b],gn);
     lo[i]=max(lo[i],(l1+l2)>>r[i]);hi[i]=min(hi[i],ceiling(u1+u2,r[i]));
     if(!r[i]){
       lo[i]=max(lo[i],lo[i-1]);hi[i-1]=min(hi[i-1],hi[i]);
       if(hi[i]<=lo[i-1])return false;
     }
     if(lo[i]>hi[i]||lo[i]>=2*U)return false;
     Z low=lo[i]<<r[i],high=hi[i]<<r[i];
     if(high<l1||high<=l2)return false;
     hi[a]=min(hi[a],expand(high-l2,amax[i]));
     hi[b]=min(hi[b],expand(high-l1,gn));
     if(low>u2)lo[a]=max(lo[a],expand(low-u2,amin0[i]));
     if(low>u1)lo[b]=max(lo[b],expand(low-u1,gn));
     if(lo[a]>hi[a]||lo[b]>hi[b]||lo[a]>=2*U||lo[b]>=2*U)return false;
     if(tail[i]){
       auto top=[](Z z){return z>>64?127-__builtin_clzll(uint64_t(z>>64)):63-__builtin_clzll(uint64_t(z));};
       if(low>u2&&hi[a]>0)amax[i]=min(amax[i],top(hi[a])-top(low-u2)+1);
       if(lo[a]>high-l2)amin0[i]=max(amin0[i],top(lo[a])-top(high-l2));
       if(amin0[i]>amax[i])return false;
       if(!D.at_least(a,i,amin0[i]+r[a]))return false;
       if(amax[i]!=1000000&&!D.at_least(i,a+1,-amax[i]))return false;
       amin0[i]=max(amin0[i],D.M[a+1][i]);
       amax[i]=min(amax[i],maximum(i));if(amin0[i]>amax[i])return false;
     }
   }
   if(!guard_consistent(D,amin0,amax))return false;
   int w[12]{1};
   for(int i=1;i<=N;i++){
      const int a=p[i],b=q[i],gn=newer_gap[i];
      if(lo[i]>hi[i])return false;
      Poly merged;
      for(auto [key,c]:x[i].P){
         unsigned removed=0;int shift=0;
         for(unsigned e=key;e;e&=e-1){
           int t=__builtin_ctz(e);
           if(amin0[t]==amax[t]&&amax[t]<=23){removed|=1u<<t;shift+=amax[t];}
         }
         if(shift>=127||((c>>shift)<<shift)!=c){removed=0;shift=0;}
         merged.emplace_back(key^removed,c>>shift);
      }
      sort(merged.begin(),merged.end(),[](auto& a,auto& b){return a.first<b.first;});
      Z l=0,h=0;int cap=0;
      for(size_t j=0;j<merged.size();){
        unsigned key=merged[j].first;Z c=0;
        do{c+=merged[j++].second;}while(j<merged.size()&&merged[j].first==key);
        int low=0,high=0;
        for(unsigned e=key;e;e&=e-1){int k=__builtin_ctz(e);low+=amin0[k];high+=amax[k];}
        l+=floor2(c,high);h+=ceiling(c,low);cap+=count(c);
      }
      lo[i]=max(lo[i],l);hi[i]=min(hi[i],h);if(lo[i]>hi[i])return false;
      int raw=w[a]+w[b];
      w[i]=min({raw,x[i].H,cap});
      for(int bits:{21,18,15,12,9,6,4}){
        int shift=105-bits;
        int minA=int(floor2(lo[a],shift+amax[i])),maxA=int(floor2(hi[a],shift+amin0[i]));
        int minB=int(floor2(lo[b],shift+gn)),maxB=int(floor2(hi[b],shift+gn));
        if(minA>maxA||minB>maxB)return false;
        if((1LL+maxA-minA)*(1LL+maxB-minB)>128)continue;
        int minSum=max(1<<(bits+r[i]),int(floor2(lo[i]<<r[i],shift)));
        int maxSum=min((2<<(bits+r[i]))-1,int(floor2(hi[i]<<r[i],shift)));
        if(!r[i])minSum=max(minSum,int(floor2(lo[i-1],shift)));
        int best=-1000;
        for(int carry=0;carry<=1;carry++)for(int A=minA;A<=maxA;A++){
          int from=max(minB,minSum-A-carry),to=min(maxB,maxSum-A-carry);
          for(int B=from;B<=to;B++)
           best=max(best,raw-count(unsigned(A))-count(unsigned(B))-2*carry+count(unsigned(A+B+carry)));
        }
        w[i]=min(w[i],best);
      }
      if(w[i]<=0)return false;
   }
   if(w[N]<T)return false;
   for(int K:{6,9,12})if(!prefix_fixpoint(lo,hi,amin0,amax,K))return false;
   for(int K:{5,7,9,11})if(!joint_fraction(lo,hi,amin0,amax,K))return false;
   return true;
 }
 bool explore(int i,const Matrix& G){
   if(!need(i,G))return false;
   if(i>N)return solve_contract(G);
   if(++use>cap){over=true;return true;}
   int a=p[i],b=q[i];
   for(int h=(b==i-1||r[i])?0:1;h>=max(0,G.M[b+1][i]);h--){
     Matrix P=G;
     if(!impose(P,i,b,h,false))continue;
     if(b<i-1&&h==0&&x[b].lo>=x[i-1].hi)continue;
     int start=max({h,P.M[a+1][i],a==i-1?1:0});
     if(sortable[i])start=max(start,amin[i-1]);
     for(int g=max(K,start);g>=start;g--){
       bool sym=g>=K;
       int d=g-h,carry=(h+r[i])!=0;
       if(carry&&d>=x[b].H)continue;
       if(!sym&&a<b&&d==0&&x[a].lo>=x[b].hi)continue;
       Z maxsum=ceiling(x[b].hi,h+r[i])+ceiling(x[a].hi,g+r[i]);
       if(maxsum<U||(!r[i]&&maxsum<=x[i-1].lo))continue;
       Matrix D=P;
       if(!impose(D,i,a,g,sym))continue;
       if(a==0&&i<anchor&&!D.at_least(0,i,g+1))continue;
       if(i==anchor&&!sym&&!D.at_least(i,0,-g))continue;
       bool past=true;
       for(int j=1;j<i&&past;j++){
         Z ub=evaluate(x[j].P,D);
         if(ub<U||(!r[j]&&ub<=x[j-1].lo))past=false;
       }
       if(!past)continue;
       amin[i]=g;newer_gap[i]=h;tail[i]=sym;
       const Poly &A=x[a].P,&B=x[b].P;
       Poly& C=x[i].P;C.clear();
       size_t v=0,w=0;unsigned offset=sym?(1u<<i):0;
       int sA=r[i]+(sym?0:g),sB=r[i]+h;
       int ones=0;
       while(v<A.size()||w<B.size()){
         unsigned x=v<A.size()?A[v].first|offset:~0u;
         unsigned y=w<B.size()?B[w].first:~0u;
         unsigned z=min(x,y);Z c=0;
         if(x==z){Z term=A[v++].second; if(((term>>sA)<<sA)!=term)throw logic_error("inexact");c+=term>>sA;}
         if(y==z){Z term=B[w++].second; if(((term>>sB)<<sB)!=term)throw logic_error("inexact");c+=term>>sB;}
         C.emplace_back(z,c);ones+=count(c);
       }
       Z low=C.front().first?0:C.front().second, high=evaluate(C,D);
       int W=min(ones,(a==b&&d==0&&!sym)?x[b].H:x[a].H+x[b].H-(carry?d+1:0));
       W=leading_bound(i,h,g,sym,D,W);
       if(W<=0||low>=2*U||high<U)continue;
       low=max(low,U);
       if(W<=106)high=min(high,2*U-(U>>(W-1)));
       if(low>high||(!r[i]&&high<=x[i-1].lo))continue;
       x[i].H=W;x[i].lo=low;x[i].hi=high;
       if(explore(i+1,D))return true;
     }
   }
   return false;
 }
};
int main(int argc,char**argv){
 int id,lev;
 while(cin>>id>>lev){
   Run a; Matrix G;
   if(argc>1)a.K=stoi(argv[1]);
   if(argc>2)a.cap=stol(argv[2]);
   if(argc>3)a.T=stoi(argv[3]);
   if(a.K<2||a.K>9||lev<=0||lev>=N)throw invalid_argument("bounds");
   a.r[lev]=a.r[N]=1;
   bool go=true;
   for(int j=1,u,v;j<=N;j++){cin>>u>>v;a.p[j]=min(u,v);a.q[j]=max(u,v);
    if(u<0||v<0||u>=j||v>=j)throw invalid_argument("DAG");
    go &= G.at_least(j-1,j,a.r[j-1]);
    if(a.q[j]<j-1)go &=G.at_least(j,j-1,-a.r[j-1]);
   }
   for(int j=1,z;j<=N;j++)cin>>z;
   for(int j=2;j<=N;j++){
     bool safe=a.p[j]==j-1&&a.q[j]==j-1&&a.p[j-1]==j-2&&a.q[j-1]==j-2&&!a.r[j]&&!a.r[j-1];
     for(int k=j;k<=N;k++)if(a.p[k]==j-2||a.q[k]==j-2)safe=false;
     for(int k=j+1;k<=N;k++)if(a.p[k]==j-1||a.q[k]==j-1)safe=false;
     a.sortable[j]=safe;
     bool eligible=a.p[j]==j-1&&a.q[j]==j-1&&a.p[j-1]==j-2&&a.q[j-1]==j-2&&!a.r[j]&&!a.r[j-1];
     for(int k=j+1;k<=N;k++)if(a.p[k]==j-1||a.q[k]==j-1)eligible=false;
     a.guarded[j]=eligible&&!safe;
   }
   a.x[0]={{{0,U}},U,U,1};
   bool reject=true;
   if(go)for(int k=1;k<=N;k++)if(a.p[k]==0){
     a.anchor=k;
     if(a.explore(1,G)){reject=false;break;}
   }
   cout<<id<<' '<<reject<<' '<<a.use<<' '<<a.over<<endl;
 }
}
