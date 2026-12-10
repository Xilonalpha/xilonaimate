#include <gmpxx.h>
#include <cstdint>
#include <unordered_map>
#include <functional>
#include <vector>
#include <algorithm>
#include <iostream>
#include <map>
#include <numeric>
#include <tuple>
#include <sstream>
#include <string>
#include <stdexcept>
using Z=mpz_class;
using I=std::vector<int>;
using J=std::vector<Z>;
int bits(const Z& z){return z==0?0:mpz_sizeinbase(z.get_mpz_t(),2);}
int weight(const Z& z){return mpz_popcount(z.get_mpz_t());}
int bit(int x){return __builtin_ctz(unsigned(x));}
int ratio(const Z& a,const Z& b){
 int t=bits(a)-bits(b);if(t>=0?a<(b<<t):(a<<(-t))<b)--t;return t;
}
struct E{
 int n,j,end,ms,rs,h,q,budget,V=0,threshold,margin=0,open_leaves=0;
 bool checkpoint=false, chronology=false, rise_extra=false, rise_coupled=false, ordered_phase=false, affine_mode=false, offset_mode=false, cycle=false, matrix_mode=false, use_components=false, long_mode=false, core_mode=false, signed_core=false;
 I rep,ofs;
 static constexpr int INF=1000000;
 std::vector<I> dist;
 int rel_a=-1,rel_b=-1,rel_d=0;
 I a,b; std::vector<I> pol,rows;
 I rhs,serial; std::vector<std::tuple<int,int,bool>> phases;
 std::vector<std::vector<std::pair<int,int>>> chronological,core_chron;
 J coefficients; I sums,small;
 bool read(){
  if(!(std::cin>>n>>j>>end))return false;
  if(n<3||n>11||margin<0||margin>=(1<<(n-2)))throw std::runtime_error("invalid prefix parameters");
  threshold=(1<<(n-2))-margin;
  a.resize(n);b.resize(n);
  for(auto& u:a)std::cin>>u;
  for(auto& u:b)std::cin>>u;
  int k;std::cin>>k;
  rows.assign(k,I(n));rhs.resize(k);
  for(int t=0;t<k;t++){for(auto& x:rows[t])std::cin>>x;std::cin>>rhs[t];}
  rel_a=rel_b=-1;rel_d=0;
  if(affine_mode&&k>=2&&rhs[k-2]>=0&&rhs[k-2]<=3&&rhs[k-1]==-rhs[k-2]){
   int aa=-1,bb=-1;bool good=true;
   for(int t=0;t<n;++t){
    int v=rows[k-2][t];
    if(rows[k-1][t]!=-v){good=false;break;}
    if(v==-1&&aa<0)aa=t;else if(v==1&&bb<0)bb=t;else if(v)good=false;
   }
   if(good&&aa>=0&&bb>aa){rel_a=aa;rel_b=bb;rel_d=rhs[k-2];}
  }
  cycle=false;
  dist.assign(n,I(n,INF));
  if(offset_mode){
   for(int i=0;i<n;++i)dist[i][i]=0;
   for(int r=0;r<k;++r){
    int a=-1,b=-1;bool good=true;
    for(int t=0;t<n;++t){
     int x=rows[r][t];
     if(x==1&&a<0)a=t;else if(x==-1&&b<0)b=t;else if(x)good=false;
    }
    if(good&&a>=0&&b>=0)dist[a][b]=std::min(dist[a][b],rhs[r]);
   }
   for(int k=0;k<n;++k)for(int i=0;i<n;++i)if(dist[i][k]!=INF)
    for(int j=0;j<n;++j)if(dist[k][j]!=INF)
     dist[i][j]=std::min(dist[i][j],dist[i][k]+dist[k][j]);
   for(int i=0;i<n;++i)if(dist[i][i]<0)cycle=true;
  }
  use_components=false;rep.resize(n);ofs.assign(n,0);
  if(matrix_mode&&!cycle){
   int merged=0;
   for(int i=0;i<n;++i){
    int r=i;
    for(int q=0;q<n;++q)if(dist[i][q]!=INF&&dist[q][i]!=INF&&dist[i][q]+dist[q][i]==0
       &&std::pair<int,int>(-dist[i][q],q)<std::pair<int,int>(-dist[i][r],r))r=q;
    rep[i]=r;ofs[i]=dist[i][r];merged+=i!=r;
   }
   use_components=merged>=2||(merged>=1&&rel_a<0);
  }
  serial.assign(n,0);
  if(ordered_phase)for(int i=0;i+1<n;++i)for(int r=0;r<k;++r){
   if(rhs[r]!=0)continue;
   bool good=true;
   for(int t=0;t<n;++t)if(rows[r][t]!=int(t==i)-int(t==i+1)){good=false;break;}
   if(good){serial[i]=1;break;}
  }
  pol.assign(n+1,{});pol[0]={0};
  for(int i=0;i<n;++i){pol[i+1]=pol[a[i]];for(auto u:pol[b[i]])pol[i+1].push_back(u|(1<<i));}
  chronological.assign(n,{});
  if(chronology)for(int i=0;i<n;++i)if(a[i]!=i){
    std::map<int,int> signed_poly;
    for(int m:pol[i+1])++signed_poly[m];
    for(int m:pol[i])--signed_poly[m];
    for(auto [m,c]:signed_poly)if(c)chronological[i].emplace_back(m,c);
  }
  core_chron.assign(n,{});
  if(core_mode){
   I dom(n+1);dom[0]=1;
   for(int i=0;i<n;++i)dom[i+1]=(1<<(i+1))|(dom[a[i]]&dom[b[i]]);
   for(int i=0;i<n;++i)if(a[i]!=i){
    const int mask=dom[i]&dom[i+1], r=31-__builtin_clz(unsigned(mask));
    if(r==0)continue;
    std::vector<I> Q(n+1);Q[r]={0};
    std::function<const I&(int)> at=[&](int v)->const I& {
      if(!Q[v].empty())return Q[v];
      if(v<r)throw std::runtime_error("bad dominator");
      Q[v]=at(a[v-1]);
      for(int q:at(b[v-1]))Q[v].push_back(q|(1<<(v-1)));
      return Q[v];
    };
    std::map<int,int> signed_poly;
    for(int q:at(i+1))++signed_poly[q];
    for(int q:at(i))--signed_poly[q];
    for(auto [m,c]:signed_poly)if(c)core_chron[i].emplace_back(m,c);
   }
  }
  phases={{j-1,2,false},{j,2,true},{n-1,4,false},{n,4,true}};
  coefficients.resize(1<<n);sums.resize(1<<n);small.resize(1<<n);
  return true;
 }
 std::pair<Z,J> evaluate(const I& ss,int k){
  int scale=0;for(int u:ss)if(u>=0)scale+=u;
  if(scale>1200)throw std::runtime_error("bit_resource");
  Z d=Z(1)<<scale;J v(k+1);v[0]=d;
  for(int i=0;i<k;++i)v[i+1]=v[a[i]]+(ss[i]<0?Z(0):Z(v[b[i]]>>ss[i]));
  return {d,v};
 }
 bool affine_chron(const std::vector<std::pair<int,int>>& Q,const I& lo,const I& hi){
   int scale=std::accumulate(ofs.begin(),ofs.end(),0);
   bool changed=use_components||scale>0;
   for(int i=0;i<n;++i)if(lo[i]==hi[i]){scale+=lo[i];changed=true;}
   if(!changed||scale>1200)return false;
   std::unordered_map<uint64_t,Z> bins;
   for(auto [mask,c]:Q){
     int q=scale;uint64_t key=0;
     for(int m=mask;m;m&=m-1){
       int v=bit(m);
       if(lo[v]==hi[v])q-=lo[v];
       else {q-=ofs[v];key+=uint64_t(1)<<(4*rep[v]);}
     }
     bins[key]+=Z(c)<<q;
   }
   std::vector<std::pair<int,Z>> terms;
   int endscale=0;
   for(auto& row:bins)if(row.second!=0){
     int e=0;bool finite=true;uint64_t key=row.first;
     const I& pt=row.second>0?lo:hi;
     for(int v=0;key;++v,key>>=4)if(key&15){
       if(pt[v]<0){finite=false;break;}
       e+=int(key&15)*pt[v];
     }
     if(finite){endscale=std::max(endscale,e);terms.emplace_back(e,row.second);}
   }
   if(endscale>1600)return false;
   Z upper=0;
   for(auto& row:terms)upper+=row.second<<(endscale-row.first);
   return upper<=0;
 }
 bool polarity_match(const std::vector<std::pair<int,int>>& Q,const I& lo,const I& hi){
   I A,B;
   for(auto [m,c]:Q){
     if(c>0)A.insert(A.end(),c,m);
     else B.insert(B.end(),-c,m);
   }
   if(A.size()>B.size()||B.size()>64)return false;
   auto dominates=[&](int a,int b){
     I u,v;
     for(int x=a&~b;x;x&=x-1)u.push_back(bit(x));
     for(int x=b&~a;x;x&=x-1)v.push_back(bit(x));
     // Prefer to pair negative coordinates without a finite upper bound.
     std::stable_sort(v.begin(),v.end(),[&](int x,int y){return (hi[x]<0)>(hi[y]<0);});
     int bound=0;
     for(int y:v){
       int best=-INF,sel=-1;
       for(int t=0;t<int(u.size());++t)if(u[t]>=0&&dist[y][u[t]]!=INF){
         int gain=-dist[y][u[t]]-lo[u[t]];
         if(gain>best){best=gain;sel=t;}
       }
       if(hi[y]>=0&&(sel<0||best<=-hi[y]))bound-=hi[y];
       else if(sel>=0){bound-=dist[y][u[sel]];u[sel]=-1;}
       else return false;
     }
     for(int x:u)if(x>=0)bound+=lo[x];
     return bound>=0;
   };
   std::vector<I> E(A.size());
   for(int i=0;i<int(A.size());++i){
     for(int j=0;j<int(B.size());++j)if(dominates(A[i],B[j]))E[i].push_back(j);
     if(E[i].empty())return false;
   }
   I match(B.size(),-1);
   for(int i=0;i<int(A.size());++i){
     I seen(B.size());
     std::function<bool(int)> search=[&](int a){
       for(int b:E[a])if(!seen[b]){
         seen[b]=1;
         if(match[b]<0||search(match[b])){match[b]=a;return true;}
       }
       return false;
     };
     if(!search(i))return false;
   }
   return true;
 }
 std::string solve(I lo,I hi){
  if(checkpoint && V>=budget){++V;++open_leaves;return "[[],\"pending\"]";}
  if(++V>budget)throw std::runtime_error("node_budget");
  std::ostringstream log;
  log<<"[";bool sep=false;
  auto finish=[&](const std::string& p){return "["+log.str()+"],"+p+"]";};
  auto set=[&](int i,int z,bool upper,int type,int index){
   if(upper?(hi[i]!=-1&&hi[i]<=z):lo[i]>=z)return false;
   if(sep)log<<",";
   sep=true;log<<"["<<int(upper)<<","<<i<<","<<z<<","<<type<<","<<index<<"]";
   if(upper)hi[i]=z<0?-2:z;else lo[i]=z;
   return true;
  };
  if(cycle)return finish("\"diff-cycle\"");
  try { while(true){
   if(std::accumulate(lo.begin(),lo.end(),0)>1200)throw std::runtime_error("bit_resource");
   for(int i=0;i<n;i++)if(hi[i]!=-1&&hi[i]<lo[i])return finish("\"empty\"");
   bool again=false;
   for(int k=0;k<int(rows.size());++k){
    auto& r=rows[k];int low=0,gone=0;
    for(int i=0;i<n;++i)if(r[i]>0)low+=r[i]*lo[i];else if(r[i]<0){if(hi[i]<0)++gone;else low+=r[i]*hi[i];}
    if(!gone&&low>rhs[k])return finish("[\"row\","+std::to_string(k)+"]");
    if(gone>1)continue;
    for(int i=0;i<n;++i)if(r[i]&&(!gone||(r[i]<0&&hi[i]<0))){
     int v=rhs[k]-low+(r[i]<0&&hi[i]<0?0:r[i]*(r[i]>0?lo[i]:hi[i]));
     // Initial exact geometry, sorting and branching rows are unit.
     if(r[i]>0)again=set(i,v,true,0,k);
     else again=set(i,-v,false,0,k);
     if(again)break;
    }
    if(again)break;
   }
   if(again)continue;
   if(chronology)for(int i=0;i<n;++i)if(!chronological[i].empty()){
     I powers,coeff;
     int scale=0;
     for(auto [m,c]:chronological[i]){
       const I& point=c>0?lo:hi;
       int s=0;bool finite=true;
       for(int x=m;x;x&=x-1){
         auto z=point[bit(x)];if(z<0){finite=false;break;}s+=z;
       }
       if(!finite)continue;
       scale=std::max(scale,s);powers.push_back(s);coeff.push_back(c);
     }
     if(scale>1200)continue;
     Z upper=0;
     for(size_t x=0;x<powers.size();++x)upper+=Z(coeff[x])<<(scale-powers[x]);
     if(upper<=0)return finish("[\"chron\","+std::to_string(i)+"]");
   }
   if(core_mode)for(int i=0;i<n;++i)if(!core_chron[i].empty()){
     I powers,coeff;int scale=0;
     for(auto [m,c]:core_chron[i]){
       const I& point=c>0?lo:hi;
       int s=0;bool finite=true;
       for(int x=m;x;x&=x-1){int z=point[bit(x)];if(z<0){finite=false;break;}s+=z;}
       if(finite){scale=std::max(scale,s);powers.push_back(s);coeff.push_back(c);}
     }
     if(scale<=1200){
       Z upper=0;
       for(size_t x=0;x<powers.size();++x)upper+=Z(coeff[x])<<(scale-powers[x]);
       if(upper<=0)return finish("[\"chron-core\","+std::to_string(i)+"]");
     }
     if(signed_core&&affine_chron(core_chron[i],lo,hi))return finish("[\"chron-affine\","+std::to_string(i)+"]");
     if(polarity_match(core_chron[i],lo,hi))return finish("[\"chron-match\","+std::to_string(i)+"]");
   }
   auto [dL,vL]=evaluate(lo,n);
   auto [dH,vH]=evaluate(hi,n-1);
   for(int t=0;t<int(phases.size())&&!again;++t){
    auto [k,B,want]=phases[t];auto& v=want?vL:vH;const I& box=want?lo:hi;
    Z target=(want?dL:dH)*B;
    if(want?v[k]<target:v[k]>=target)return finish("[\"phase\","+std::to_string(t)+"]");
    for(int i=0;i<k;++i)if(hi[i]!=lo[i]){
     J tmp(k+1);tmp[i+1]=v[b[i]];
     for(int s=i+1;s<k;++s)tmp[s+1]=tmp[a[s]]+(box[s]<0?Z(0):Z(tmp[b[s]]>>box[s]));
     Z c=tmp[k];if(c==0)continue;
     Z base=v[k]-(box[i]<0?Z(0):Z(c>>box[i]));
     if(base>=target)continue;
     int x=ratio(c,target-base)+(want?0:1);
     if(set(i,x,want,1,t)){again=true;break;}
    }
   }
   if(again)continue;
   if(offset_mode)for(int i=0;i<n&&!again;++i)if(hi[i]!=lo[i]){
    I L=lo,H=hi;
    bool badL=false,badH=false,moreL=false,moreH=false;
    for(int v=0;v<n;++v){
     if(dist[i][v]!=INF){
      L[v]=std::max(L[v],lo[i]+1-dist[i][v]);
      badL|=hi[v]>=0&&L[v]>hi[v];
      moreL|=v!=i&&L[v]!=lo[v];
     }
     if(dist[v][i]!=INF){
      int t=lo[i]+dist[v][i];
      if(H[v]<0||t<H[v])H[v]=t;
      badH|=H[v]<lo[v];
      moreH|=v!=i&&H[v]!=hi[v];
     }
    }
    if(badL){again=set(i,lo[i],true,8,1);continue;}
    if(badH){again=set(i,lo[i]+1,false,8,0);continue;}
    if(!moreL&&!moreH)continue;
    std::pair<Z,J> low,high;
    if(moreL)low=evaluate(L,n);
    if(moreH)high=evaluate(H,n-1);
    for(int t=0;t<int(phases.size())&&!again;++t){
     auto [k,B,want]=phases[t];
     if(i>=k||(want?!moreL:!moreH))continue;
     auto& a=want?low:high;
     if(want?a.second[k]<B*a.first:a.second[k]>=B*a.first)
      again=set(i,lo[i]+int(!want),want,8,t);
    }
   }
   if(again)continue;
   if(ordered_phase)for(int i=0;i<n&&!again;++i)if(hi[i]!=lo[i]){
    int l=i,r=i;
    while(l>0&&serial[l-1])--l;
    while(r+1<n&&serial[r])++r;
    for(int t=0;t<int(phases.size())&&!again;++t){
     auto [k,B,want]=phases[t];
     if(i>=k||(want?i==r:i==l))continue;
     I pt=want?lo:hi;
     if(want)for(int v=i;v<=r;++v)pt[v]=std::max(pt[v],lo[i]+1);
     else for(int v=l;v<=i;++v)if(pt[v]<0||pt[v]>lo[i])pt[v]=lo[i];
     auto [D,X]=evaluate(pt,k);
     if(want?X[k]<B*D:X[k]>=B*D)again=set(i,lo[i]+int(!want),want,6,t);
    }
   }
   if(again)continue;
   // Sorted suffix: a bound on one gap also bounds the gaps to its
   // left or right. Use that joint dyadic endpoint, not independent ones.
   for(int i=end;i<n&&!again;++i)if(hi[i]!=lo[i]){
     int L=lo[i]+1;
     I pt=lo;for(int z=i;z<n;++z)pt[z]=std::max(pt[z],L);
     auto [den,V]=evaluate(pt,n);
     if(V[n]<4*den){again=set(i,L-1,true,4,3);continue;}
     if(i<n-1){
       pt=hi;for(int z=end;z<=i;++z)if(pt[z]<0||pt[z]>lo[i])pt[z]=lo[i];
       auto [dd,A]=evaluate(pt,n-1);
       if(A[n-1]>=4*dd)again=set(i,lo[i]+1,false,4,2);
     }
   }
   if(again)continue;
   I w(n+1);w[0]=1;
   for(int i=0;i<n;++i){
    int g=int(i>=j)-int(a[i]>=j),t=lo[i]+int(i>=j)-int(b[i]>=j);
    w[i+1]=w[a[i]]+w[b[i]];
    if(i+1==j||i+1==n)w[i+1]-=1+std::max(g,t);
    else if(hi[i]==lo[i]&&t==g)--w[i+1];
    if(w[i+1]<=0)return finish("\"carry\"");
   }
   if(w[n]<=threshold)return finish("\"carry\"");
   I extra(n);
   if(rise_extra){
    vH.push_back(vH[a[n-1]]+(hi[n-1]<0?Z(0):Z(vH[b[n-1]]>>hi[n-1])));
    I v(n+1);v[0]=1;
    for(int i=0;i<n;++i){
     int g=int(i>=j)-int(a[i]>=j),t=lo[i]+int(i>=j)-int(b[i]>=j);
     v[i+1]=v[a[i]]+v[b[i]];
     if(i+1==j||i+1==n){
      int d=std::max(g,t),h=i+1==j?1:2;
      v[i+1]-=1+d;
      if((vH[i+1]<<(d+1))>=((dH<<(d+1+h))+(dH<<h))){--v[i+1];extra[i]=1;}
     }else if(hi[i]==lo[i]&&t==g)--v[i+1];
     if(v[i+1]<=0)return finish("\"rise-extra\"");
    }
    if(v[n]<=threshold)return finish("\"rise-extra\"");
   }
   if(set(n-1,w[a[n-1]]+w[b[n-1]]-threshold-2-int(b[n-1]<j),true,2,0))continue;
   int fixed=0,fc=0,all=0;
   for(int u=0;u<n;++u){all+=lo[u];if(lo[u]==hi[u]){fixed|=1<<u;fc+=lo[u];}}
   if(all>1200)throw std::runtime_error("bit_resource");
   for(int m=1;m<(1<<n);++m){
    int i=bit(m),u=m&(m-1);small[m]=small[u]+(fixed>>i&1?lo[i]:0);sums[m]=sums[u]+lo[i];
   }
   I ids;
   bool pack_rel=rel_a>=0&&!(fixed>>rel_a&1)&&!(fixed>>rel_b&1);
   const int A=pack_rel?1<<rel_a:0,B=pack_rel?1<<rel_b:0,D=pack_rel?rel_d:0;
   const std::string prefix=use_components?"\"matrix-prefix\"":rel_a>=0?"\"rel-prefix\"":rise_coupled?"\"rise-prefix\"":"\"prefix\"";
   auto cap_mass=[&](int k,int cap,const I& mass,int pivot){
    auto required=[&](Z target){
      Z accum=0; int seen=0;
      for(int i=int(mass.size())-1;i>=0;--i)if(mass[i]){
        int m=mass[i];Z extra=Z(m)<<i;
        if(accum+extra>=target){
          Z missing=target-accum;
          Z q=(missing+(Z(1)<<i)-1)>>i;
          return seen+int(q.get_ui());
        }
        accum+=extra;seen+=m;
      }
      return cap+1;
    };
    int level=(k==n?2:int(k>=j));
    int q=required(Z(1)<<(pivot+level));
    int upper=(q>cap)?0:cap-q+1;
    // At a rise, the shifted minor cannot supply more than its
    // binade upper endpoint. The actual major must already contain
    // a head of ones immediately below the next power of two.
    for(int t:{j,n})if(a[t-1]==k){
      int next=(t==j?1:2), minor=int(b[t-1]>=j);
      int L=lo[t-1]+next-minor-1;
      const Z head=Z(1)<<(pivot+next);
      for(int c=2;c<=std::min(long_mode?80:16,L);++c){
        q=required(head-(Z(1)<<(pivot+next-c)));
        if(q>cap)return 0;
        upper=std::min(upper,cap-q+c);
      }
    }
    return upper;
   };
   auto capped=[&](int k,bool deep){
    std::fill(coefficients.begin(),coefficients.end(),Z(0));ids.clear();
    for(int m:pol[k]){
      int x=m&~fixed;
      int constant=fc-small[m]+D;
      if(pack_rel&&(x&B)){
       constant-=D;
       if(!(x&A))x=(x^B)|A;
      }
      if(!coefficients[x])ids.push_back(x);
      coefficients[x]+=Z(1)<<constant;
    }
    int cap=0;for(int x:ids)cap+=weight(coefficients[x]);
    if(!deep)return cap;
    I mass(all+16);
    for(int x:ids){
     const Z& v=coefficients[x];int e=all-fc-D-sums[x]+((x&B)?lo[rel_b]-lo[rel_a]:0);
     for(auto u=mpz_scan1(v.get_mpz_t(),0);u!=~0UL;u=mpz_scan1(v.get_mpz_t(),u+1))
       ++mass.at(e+int(u));
    }
    return cap_mass(k,cap,mass,all);
   };
   auto component_cap=[&](int k,bool deep){
    int shift=std::accumulate(ofs.begin(),ofs.end(),fc);
    int pivot=all+shift-fc;
    if(pivot>2000)throw std::runtime_error("bit_resource");
    std::unordered_map<uint64_t,Z> bins;
    for(int m:pol[k]){
      uint64_t key=0;int q=shift;
      for(int b=m;b;b&=b-1){
       int i=bit(b);
       if(fixed>>i&1)q-=lo[i];
       else {q-=ofs[i];key+=uint64_t(1)<<(4*rep[i]);}
      }
      bins[key]+=Z(1)<<q;
    }
    int cap=0;for(auto& x:bins)cap+=weight(x.second);
    if(!deep)return cap;
    I mass(pivot+16);
    for(auto& x:bins){
     int e=pivot-shift;uint64_t key=x.first;
     for(int i=0;key;++i,key>>=4)e-=int(key&15)*lo[i];
     const Z& v=x.second;
     for(auto u=mpz_scan1(v.get_mpz_t(),0);u!=~0UL;u=mpz_scan1(v.get_mpz_t(),u+1))
       ++mass.at(e+int(u));
    }
    return cap_mass(k,cap,mass,pivot);
   };
   for(int i=0;i<n;++i){
    int g=int(i>=j)-int(a[i]>=j),t=lo[i]+int(i>=j)-int(b[i]>=j);
    int v=w[a[i]]+w[b[i]];
    if(i+1==j||i+1==n)v-=1+std::max(g,t)+(rise_coupled?extra[i]:0);
    else if(hi[i]==lo[i]&&t==g)--v;
    if(i+1==n || i+1==j || i+1==n-1 || i+1<=end || i+1==a[j-1])
      v=std::min(v,use_components?component_cap(i+1,i+1>=j||i+1==a[j-1]):capped(i+1,i+1>=j||i+1==a[j-1]));
    w[i+1]=v;
    if(v<=0)return finish(prefix);
   }
   if(w[n]<=threshold)return finish(prefix);
   if(set(n-1,w[a[n-1]]+w[b[n-1]]-threshold-2-int(b[n-1]<j),true,use_components?9:rel_a>=0?7:rise_coupled?5:3,0))continue;
   if(use_components)capped(n,false);
   int best=-1; std::tuple<int,int,int,int> score;
   for(int i=0;i<n;++i)if(hi[i]!=lo[i]){
    int skips=0,bits_i=1<<i;
    for(int m:ids)if((m&bits_i)&&coefficients[m^bits_i]){
     Z l=coefficients[m^bits_i],r=coefficients[m];
     skips+=weight(l)+weight(r)-weight((l<<lo[i])+r);
    }
    auto s=std::tuple(-skips,hi[i]<0?10000:hi[i]-lo[i],lo[i],i);
    if(best==-1||s<score){best=i;score=s;}
   }
   if(best<0)throw std::runtime_error("unknown_point");
   int delim=lo[best];
   if(matrix_mode&&hi[best]>=0&&hi[best]-lo[best]>=6&&std::get<0>(score)==0)
     delim=lo[best]+(hi[best]-lo[best])/2;
   I hl=hi,lr=lo;hl[best]=delim;lr[best]=delim+1;
   std::string left=solve(lo,hl),right=solve(lr,hi);
   return finish("[\"split\","+std::to_string(best)+","+std::to_string(delim)+","+left+","+right+"]");
  }} catch(const std::runtime_error& e) {
   std::string reason=e.what();
   if(!checkpoint || (reason!="bit_resource" && reason!="unknown_point"))throw;
   ++open_leaves;
   return finish("\"pending\"");
  }
 }
};
int main(int argc,char**argv){
 E z;z.budget=argc>1?std::stoi(argv[1]):100000;
 z.margin=argc>2?std::stoi(argv[2]):0;
 z.checkpoint=argc>3&&std::string(argv[3])=="checkpoint";
 z.signed_core=argc>3&&std::string(argv[3])=="rise-core-affine";
 z.core_mode=z.signed_core||(argc>3&&std::string(argv[3])=="rise-core");
 z.long_mode=z.core_mode||(argc>3&&std::string(argv[3])=="rise-frontier-long");
 z.matrix_mode=z.long_mode||(argc>3&&std::string(argv[3])=="rise-frontier");
 z.offset_mode=z.matrix_mode||(argc>3&&std::string(argv[3])=="rise-offset");
 z.affine_mode=z.offset_mode||(argc>3&&std::string(argv[3])=="rise-affine");
 z.ordered_phase=z.affine_mode||(argc>3&&std::string(argv[3])=="rise-sym");
 z.rise_coupled=z.ordered_phase||(argc>3&&(std::string(argv[3])=="rise-coupled"||std::string(argv[3])=="rise-checkpoint"));
 z.checkpoint=z.matrix_mode||z.checkpoint||(argc>3&&std::string(argv[3])=="rise-checkpoint");
 z.rise_extra=z.rise_coupled||(argc>3&&std::string(argv[3])=="rise-extra");
 z.chronology=z.rise_extra||(argc>3&&std::string(argv[3])=="chronology");
 while(z.read()){
  z.V=0;z.open_leaves=0;
  try{
   I lo(z.n,0),hi(z.n,-1);
   if(z.checkpoint){
    for(int& v:lo)std::cin>>v;
    for(int& v:hi)std::cin>>v;
    if(!std::cin)throw std::runtime_error("invalid_checkpoint_input");
   }
   auto p=z.solve(lo,hi);
   std::cout<<"{\"status\":\""<<(z.open_leaves?"partial":"closed")<<"\",\"nodes\":"<<z.V<<",\"proof\":"<<p<<"}"<<std::endl;
  }catch(const std::exception& e){std::cout<<"{\"status\":\""<<e.what()<<"\",\"nodes\":"<<z.V<<"}"<<std::endl;}
 }
}
