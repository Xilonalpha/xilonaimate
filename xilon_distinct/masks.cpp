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
  vector<pair<int,int>> form[12];
  form[0].push_back({0,1});
  for(int i=1;i<=11;i++){
   if(req[i-1])for(auto [m,c]:form[i-1])form[i].push_back({m|(1<<(i-1)),c});
   else{
    map<int,int> tmp;
    for(auto [m,c]:form[p[i]])tmp[m]+=c;
    for(auto [m,c]:form[q[i]])tmp[m]+=c;
    form[i].assign(tmp.begin(),tmp.end());
   }
  }
  int memo[1<<11]={}, tag[1<<11]={};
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
   auto fc=[&](int mask){
    if(tag[mask]==visits)return memo[mask];
    __uint128_t x=1;int k=0;
    for(int bits=mask;bits;bits&=bits-1){
     int e=v[__builtin_ctz(bits)+1];
     if(e&&e<CUT)x*=1+(1<<e);
     else k++;
    }
    int pc=__builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));
    tag[mask]=visits;return memo[mask]=pc<<k;
   };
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
    int formal=0;
    for(auto [m,c]:form[i])formal+=c*fc(m);
    w[i]=h=min(h,formal);
    N[i]=min(upper,small_norm(h));
    if(N[i]<J[i]||J[i]>=2*ONE)return false;
   }
   return w[11]>512;
  };
  auto visit=[&](auto &fn,int t)->bool{
   if(++visits>30000)return true;
   if(!upper_ok())return false;
   if(t==(int)pure.size())return true;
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
