#include <bits/stdc++.h>
#include <gmpxx.h>
using namespace std;
using cpp_int=mpz_class;
static int pop(const cpp_int& X){return mpz_popcount(X.get_mpz_t());}
static bool possible(int x,int h,int m,int need){
 const int rem=h-__builtin_popcount(x);
 int hi=x+(rem>0);
 auto visit=[&](auto &fn,const cpp_int &F,const cpp_int &P,int used,int k,int lower)->bool{
  if(((pop(P)+rem*pop(F))<<k)<=512)return false;
  // Accept a relaxation even if additional factors cause the output
  // to cross too many powers of two.
  if((F*hi)>=(cpp_int(need)<<used))return true;
  if(!k)return false;
  for(int e=lower;;e++){
   cpp_int A=(cpp_int(1)<<e)+1, mult=1;
   for(int j=0;j<k;j++)mult*=A;
   if(F*hi*mult < (cpp_int(need)<<(used+e*k)))return false;
   if(fn(fn,F*A,P*A,used+e,k-1,e))return true;
  }
 };
 return visit(visit,cpp_int(1),cpp_int(x),0,m,1);
}
int main(int argc,char**argv){
 int K=argc>1?atoi(argv[1]):7,L=1<<(K-1),U=2*L;
 int index,b;
 map<array<int,4>,bool> cache;
 while(cin>>index>>b){
  int p[12]={},q[12]={},v[12]={},m[12]={},d[12]={};
  for(int i=1;i<=11;i++){cin>>p[i]>>q[i];if(p[i]>q[i])swap(p[i],q[i]);d[i]=i==b||i==11;v[i]=v[i-1]+d[i]; m[i]=m[i-1]+(p[i]==q[i]&&q[i]==i-1);}
  int caps[12]={};for(int i=1;i<=11;i++)cin>>caps[i];
  vector<int> pc(U);for(int x=1;x<U;x++)pc[x]=pc[x>>1]+(x&1);
  int cut=11;
  while(cut>0&&p[cut]==q[cut]&&q[cut]==cut-1)cut--;
  int tail=11-cut;
  if(tail<2)continue;
  vector<vector<int>> H(12,vector<int>(U,-1));vector<vector<int>> nz(12);
  H[0][L]=1;nz[0]={L};
  auto gl=[&](int a,int i){return v[i]-v[a]+m[i]-m[a+1];};
  for(int i=1;i<=cut;i++){
   int a=p[i],f=q[i];
   if(nz[i-1].empty())break;
   int vl=d[i]?L:nz[i-1][0];
   int mg=gl(f,i),ng=gl(a,i);
   for(int g=mg;g<=1;g++){
    if(f==i-1 && g!=d[i])continue;
    int lower=max(g,ng);
    if(a==f && f==i-1)lower=max(lower,g+1);
    for(int h=min(lower,K);h<=K;h++){
     bool carries=g>0;
     int loss=carries?max(h,lower)-g+1:0;
     // For h=K the unknown real gap is >=K, so the loss is a lower bound.
     for(int Z:nz[f]){
      int B=Z>>g;
      auto run=[&](int X){
       int A=X>>h;
       int ha=H[a][X]+H[f][Z];
       int lz=(Z-(B<<g))<<(K-g), uz=lz+((H[f][Z]>pc[Z])?(U>>g):0);
       int lx=(X-(A<<h))<<(K-h), ux=lx+(H[a][X]>pc[X]?(U>>h):0);
       bool open=uz!=lz||ux!=lx;
       if (h==K){lx=0;ux=X+(H[a][X]>pc[X]);}
       int low=lz+lx, high=uz+ux;
       for(int t=0;t<=1;t++){
        if(t==0&&low>=U)continue;
        if(t==1&&(high<U||(high==U&&open)))continue;
        // A carry into the window also merges at least one pair below it.
        int out=A+B+t;if(out<vl||out>=U)continue;
        int w=h==g&&a==f ? H[f][Z] : ha-max(loss,pc[A]+pc[B]+2*t-pc[out]);
        w=min(w,caps[i]);
        if(w>=pc[out])H[i][out]=max(H[i][out],w);
       }
      };
      if(a==f)run(Z);
      else for(int X:nz[a]){
       if(h==g && X>Z)break;
       run(X);
      }
     }
    }
   }
   for(int k=L;k<U;k++)if(H[i][k]>=0)nz[i].push_back(k);
  }
  bool ok=false;
  int req=L<<(v[11]-v[cut]);
  for(int x:nz[cut]){
   int h=H[cut][x];
   if((h<<tail)<=512)continue;
   array<int,4> key{x,h,tail,req};
   auto got=cache.find(key);
   bool may=got==cache.end()?cache[key]=possible(x,h,tail,req):got->second;
   if(may){ok=true;break;}
  }
  if(!ok)cout<<index<<" "<<tail<<"\n";
 }
}
