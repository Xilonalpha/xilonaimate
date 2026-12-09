#include <algorithm>
#include <array>
#include <gmpxx.h>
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
 int p[12]{},q[12]{},r[12]{},amin[12]{};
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
 bool extend_tail(const Matrix& start){
   using Big=mpz_class;
   constexpr int EXTRA=395,STOP=18;
   const Big unit=Big(1)<<500;
   vector<pair<unsigned,Big>> basis[12];
   unsigned used=0;
   for(int i=0;i<=N;i++)for(auto [v,c]:x[i].P){
     Big z=static_cast<unsigned long>(c>>64);z<<=64;z+=static_cast<unsigned long>(c);z<<=EXTRA;
     basis[i].emplace_back(v,z);used|=v;
   }
   if(!used)return true;
   int mode[12]{};
   auto maximum=[&](int j,const Matrix& D){return D.M[j][p[j]]==NA?1000000:-D.M[j][p[j]]-r[p[j]];};
   auto evaluate_box=[&](const int lo[],const int hi[]){
     Big previous=unit;
     for(int i=0;i<=N;i++){
       vector<pair<unsigned,Big>> terms;
       for(const auto &[basekey,z]:basis[i]){
         unsigned key=basekey;
         int offset=0;unsigned support=key;
         while(support){
           int j=__builtin_ctz(support);support&=support-1;
           if(mode[j]>0||(hi[j]==lo[j]&&hi[j]<=32)){
             offset+=mode[j]>0?mode[j]:hi[j];key&=~(1u<<j);
           }
         }
         if(!mpz_divisible_2exp_p(z.get_mpz_t(),offset))throw logic_error("inexact folding");
         terms.emplace_back(key,z>>offset);
       }
       stable_sort(terms.begin(),terms.end(),[](auto& a,auto& b){return a.first<b.first;});
       Big lower=0,upper=0;
       int ones=0;
       for(size_t k=0;k<terms.size();){
         auto key=terms[k].first;Big sum=0;
         do{sum+=terms[k++].second;}while(k<terms.size()&&terms[k].first==key);
         int a=0,b=0;
         while(key){int j=__builtin_ctz(key);key&=key-1;a+=lo[j];b+=hi[j];}
         Big u,l;
         mpz_cdiv_q_2exp(u.get_mpz_t(),sum.get_mpz_t(),min(a,4000));
         if(b<=4000)mpz_fdiv_q_2exp(l.get_mpz_t(),sum.get_mpz_t(),b);
         lower+=l;upper+=u;ones+=mpz_popcount(sum.get_mpz_t());
       }
       if(lower>=2*unit||upper<unit||(i&&!r[i]&&upper<=previous))return false;
       if(i==N&&ones<T)return false;
       previous=max(unit,lower);
     }
     return true;
   };
   auto walk=[&](auto &fn,const Matrix& D)->bool{
     if(++use>cap){over=true;return true;}
     int mn[12]{},mx[12]{},sel=-1;
     for(unsigned v=used;v;v&=v-1){
       int j=__builtin_ctz(v);
       mn[j]=mode[j]>0?mode[j]:max({amin[j],D.M[p[j]+1][j],mode[j]<0?STOP:0});
       mx[j]=maximum(j,D);
       if(mn[j]>mx[j])return false;
       if(!mode[j]&&mn[j]<STOP&&(sel<0||mn[j]<mn[sel]))sel=j;
     }
     if(!evaluate_box(mn,mx))return false;
     if(sel<0)return true;
     for(int g=min(STOP,mx[sel]);g>=mn[sel];g--){
       Matrix next=D;
       bool far=g==STOP;
       if(!impose(next,sel,p[sel],g,far))continue;
       mode[sel]=far?-1:g;
       if(fn(fn,next))return true;
     }
     mode[sel]=0;
     return false;
   };
   return walk(walk,start);
 }
 bool explore(int i,const Matrix& G){
   if(!need(i,G))return false;
   if(i>N)return extend_tail(G);
   if(++use>cap){over=true;return true;}
   int a=p[i],b=q[i];
   for(int h=(b==i-1||r[i])?0:1;h>=max(0,G.M[b+1][i]);h--){
     Matrix P=G;
     if(!impose(P,i,b,h,false))continue;
     if(b<i-1&&h==0&&x[b].lo>=x[i-1].hi)continue;
     int start=max({h,P.M[a+1][i],a==i-1?1:0});
     for(int g=max(K,start);g>=start;g--){
       bool sym=g>=K;
       int d=g-h,carry=(h+r[i])!=0;
       if(carry&&d>=x[b].H)continue;
       if(!sym&&a<b&&d==0&&x[a].lo>=x[b].hi)continue;
       Z maxsum=ceiling(x[b].hi,h+r[i])+ceiling(x[a].hi,g+r[i]);
       if(maxsum<U||(!r[i]&&maxsum<=x[i-1].lo))continue;
       Matrix D=P;
       if(!impose(D,i,a,g,sym))continue;
       bool past=true;
       for(int j=1;j<i&&past;j++){
         Z ub=evaluate(x[j].P,D);
         if(ub<U||(!r[j]&&ub<=x[j-1].lo))past=false;
       }
       if(!past)continue;
       amin[i]=g;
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
   a.x[0]={{{0,U}},U,U,1};
   bool reject=!go||!a.explore(1,G);
   cout<<id<<' '<<reject<<' '<<a.use<<' '<<a.over<<endl;
 }
}
