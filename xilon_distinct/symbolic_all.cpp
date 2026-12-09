#include <bits/stdc++.h>
using namespace std;
constexpr int ONE=1<<20;
int ceilshift(int v,int d){
 if(d>=27)return v>0;
 return (v+(1<<d)-1)>>d;
}
int main(int argc,char**argv){
 int CUT=argc>1?atoi(argv[1]):8; assert(2<=CUT&&CUT<=10);
 const bool triples=argc<2||string(argv[1])!="--pairs";
 int id,b;
 while(cin>>id>>b){
  int p[12]={},q[12]={},rise[12]={},big[12]={},req[12]={},run[12]={},H[12]={1};
  vector<int> pure;
  for(int i=1;i<=11;i++){
   cin>>p[i]>>q[i];if(p[i]>q[i])swap(p[i],q[i]);
   rise[i]=i==b||i==11;big[i]=big[i-1]+rise[i];
   req[i-1]=(p[i]==i-1&&q[i]==i-1);
   run[i]=req[i-1]?run[i-1]:i;
   if(req[i-1])pure.push_back(i);
  }
  for(int i=1;i<=11;i++)cin>>H[i];
  auto gap=[&](int a,int b){int d=big[b]-big[a];for(int j=a+1;j<b;j++)d+=req[j];return d;};
  auto small_norm=[&](int h){return h>=22?2*ONE:h<=0?0:2*ONE-(2*ONE>>h);};
  auto propagate=[&](int *w,int from){
   for(int i=from;i<=11;i++){
    int a=p[i],f=q[i];
    int g=gap(f,i),s=gap(a,f);
    if(w[a]<=0||w[f]<=0||g>1){w[i]=0;continue;}
    int cap=w[a]+w[f];
    if(rise[i]||g==1){
     if(a==f)cap=max(w[f],cap-2);
     else cap=s>=w[f]?0:cap-s-1;
    }
    w[i]=min(w[i],cap);
   }
  };
  auto forces=[&](vector<int> nodes){
   int start=nodes.front(),end=nodes.back(),k=nodes.size();
   if(run[end]<start){
    int copyH[12];copy(H,H+12,copyH);
    int span=end-start+1;
    copyH[end]=min(copyH[end],((1<<k)-1)*H[start-1]*(1<<(span-k)));
    propagate(copyH,end+1);
    if(copyH[11]<=512)return true;
   }
   int count[12][8]={};count[0][0]=1;
   int t=0,all=(1<<k)-1;
   for(int i=1;i<=11;i++){
    if(t<k&&nodes[t]==i){
     for(int g=0;g<(1<<t);g++)count[i][g|(1<<t)]=count[p[i]][g];
     ++t;
    }else{
     for(int g=0;g<(1<<t);g++)count[i][g]=count[p[i]][g]+count[q[i]][g];
    }
   }
   int cap=0;
   for(int g=0;g<=all;g++)cap+=count[11][g]*(1<<__builtin_popcount(g));
   return cap-count[11][all]<=512;
  };
  bool ne[12][12]={}; vector<array<int,3>> forbid;
  for(int i:pure)for(int j:pure)if(i<j&&forces({i,j}))ne[i][j]=ne[j][i]=true;
  if(triples)for(int i:pure)for(int j:pure)for(int k:pure)if(i<j&&j<k&&forces({i,j,k}))forbid.push_back({i,j,k});
  vector<int> order=pure;
  stable_sort(order.begin(),order.end(),[&](int a,int c){
   auto rank=[&](int i){
    int r=0;
    for(int j:pure)if(ne[i][j])r+=2;
    for(auto T:forbid)if(T[0]==i||T[1]==i||T[2]==i)r++;
    return r+rise[i]+(i<b);
   };
   return rank(a)>rank(c);
  });

  int v[12]={},visits=0;
  auto upper_ok=[&](){
   int N[12]={ONE}, J[12]={ONE}, w[12]={1};
   for(int i=1;i<=11;i++){
    int a=p[i],f=q[i],x=ceilshift(N[a],gap(a,i)),y=ceilshift(N[f],gap(f,i));
    if(a!=f)x=min(x,ceilshift(N[f],gap(f,i)+req[f]));
    int upper=x+y, dg=gap(f,i), sep=gap(a,f);
    int h=min(H[i],w[a]+w[f]);
    if(dg>1)return false;
    bool rolled=rise[i]||dg==1;
    if(rolled){
     if(a!=f){
      if(sep>=w[f])return false;
      h=min(h,w[a]+w[f]-sep-1);
     }else h=min(h,max(w[f],2*w[f]-2));
    }
    if(req[i-1]){
     int e=v[i];
     if(!e){
      int banned=0;
      for(int j:pure)if(ne[i][j]&&v[j]&&v[j]<CUT)banned|=1<<v[j];
      for(e=1;e<CUT&&((banned>>e)&1);e++);
     }
     upper=y+ceilshift(y,e);
     if(rolled){
      if(e>=w[f])return false;
      h=min(h,2*w[f]-e-1);
     }
     __uint128_t P=1;
     int u=0;
     for(int j=i;j>run[i];j--){
      if(v[j]>0&&v[j]<CUT)P*=1+(1<<v[j]);
      else u++;
      int pc=__builtin_popcountll((uint64_t)P)+__builtin_popcountll((uint64_t)(P>>64));
      h=min(h,(w[j-1]*pc)<<u);
     }
    }
    if(i-1==f){
     int lb=J[f]>>rise[i];
     if(req[f]&&v[i]>0&&v[i]<CUT){
      lb=(J[f]+(J[f]>>v[i]))>>rise[i];
     }
     J[i]=max(ONE,lb);
    }else J[i]=ONE;
    w[i]=h;
    N[i]=min(upper,small_norm(h));
    if(N[i]<J[i]||J[i]>=2*ONE)return false;
   }
   return w[11]>512;
  };
  vector<int> mixed;
  for(int i=1;i<=11;i++)if(!req[i-1])mixed.push_back(i);
  constexpr int MAXG=7;
  int shift[12], rolls[12]={};
  fill(shift,shift+12,-1);
  auto support_ok=[&](){
   using U=__uint128_t;
   constexpr U ONE0=U(1)<<105;
   vector<pair<int,U>> T[12];T[0]={{0,ONE0}};
   U upper[12]={ONE0},lower[12]={ONE0};
   int unknown_min[12]={},wc[12]={1};
   for(int i=1;i<=11;i++){
    int j=p[i],k=q[i],e=req[i-1]?v[i]:shift[i],c=rolls[i],lo=req[i-1]?v[i]:gap(j,k);
    bool unknown= req[i-1]?e==CUT:e<0||e==MAXG;
    if(!req[i-1]&&e==MAXG)lo=max(lo,MAXG);
    if(!req[i-1]&&e>=0&&e<MAXG)lo=e;
    if(c&&lo>=wc[k])return false;
    if(!unknown&&lo==0&&j!=k&&lower[j]>=upper[k])return false;
    unknown_min[i]=lo;
    for(auto [m,x]:T[k])T[i].push_back({m,x>>c});
    for(auto [m,x]:T[j])T[i].push_back({m|(unknown?(1<<i):0),x>>(c+(unknown?0:lo))});
    sort(T[i].begin(),T[i].end(),[](auto a,auto b){return a.first<b.first;});
    unsigned k=0;
    for(auto [m,x]:T[i]){
     if(k&&T[i][k-1].first==m)T[i][k-1].second+=x;
     else T[i][k++]={m,x};
    }
    T[i].resize(k);
    int h=0;
    for(auto [m,x]:T[i]){
     int d=0;
     for(int q=m;q;q&=q-1)d+=unknown_min[__builtin_ctz(q)];
     // Round the upper sum upwards if a symbolic tail pushes a term
     // below the fixed dyadic denominator.  Lower is exact mask zero.
     if(d>=127)upper[i]+=x>0;
     else upper[i]+=(x+(U(1)<<d)-1)>>d;
     if(!m)lower[i]=x;
     h+=__builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));
    }
    wc[i]=min(H[i],min(h,wc[j]+wc[k]-(c?(lo+1):0)));
    if(upper[i]<ONE0||lower[i]>=2*ONE0||wc[i]<1||(!rise[i]&&upper[i]<=lower[i-1]))return false;
   }
   return wc[11]>512;
  };
  auto finish=[&](auto &fn,int t)->bool{
   if(++visits>22000)return true;
   if(!support_ok())return false;
   if(t==(int)mixed.size())return true;
   int i=mixed[t];
   for(int e=min(MAXG,gap(p[i],q[i]));e<=MAXG;e++){
    shift[i]=e;
    if(fn(fn,t+1))return true;
   }
   shift[i]=-1;return false;
  };
  auto cases=[&](auto &fn,int i)->bool{
   if(i==12)return finish(finish,0);
   int f=q[i],lo=max(rise[i],gap(f,i));
   if(f==i-1){rolls[i]=rise[i];return fn(fn,i+1);}
   for(int d=lo;d<=1;d++){
    rolls[i]=d;
    if(fn(fn,i+1))return true;
   }
   return false;
  };
  auto visit=[&](auto &fn,int t)->bool{
   if(++visits>22000)return true;
   if(!upper_ok())return false;
   if(t==(int)pure.size())return cases(cases,1);
   int i=order[t];
   for(int k=1;k<=CUT;k++){
    bool allowed=true;
    for(int j:pure)if(k<CUT&&ne[i][j]&&v[j]==k){allowed=false;break;}
    if(!allowed)continue;
    v[i]=k;
    for(auto T:forbid){
     int x=v[T[0]],y=v[T[1]],z=v[T[2]];
     if(!x||!y||!z||x>=CUT||y>=CUT||z>=CUT)continue;
     if(x+y==z||y+z==x||x+z==y){allowed=false;break;}
    }
    if(allowed&&fn(fn,t+1))return true;
   }
   v[i]=0;
   return false;
  };
  if(!visit(visit,0))cout<<id<<' '<<visits<<"\n";
 }
}
