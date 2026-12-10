"""Add multiplicative path cuts, with outward integer rounding."""
from pathlib import Path
import sys
CXX=r'''
   if(joint_search){
    using I=long long;using B=__int128;
    const I S=1LL<<30;
    auto ceildiv=[](B a,B b)->I{return I((a+b-1)/b);};
    auto lg=[](B a,B b){
      int t=0;
      if(a>=b){for(;a>=2*b;b*=2)++t;}
      else {for(;a<b;a*=2)--t;}
      return t;
    };
    I D[12][12];
    auto e=[&](int v){return int(v>=j)+int(v>=n);};
    auto add=[&](int i,int j,I x){D[i][j]=std::min(D[i][j],x);};
    for(int u=0;u<=n;u++)for(int v=0;v<=n;v++)
     D[u][v]=v<=u?(S>>std::max(0,e(u)-e(v)-1)):S<<(e(v)-e(u)+1);
    for(int pass=0;pass<2;pass++){
      for(int i=0;i<n;i++){
        int p=a[i],q=b[i],v=i+1,l=lo[i],h=hi[i];
        I x=l<=36?ceildiv(D[p][q],1LL<<l):1;
        I y=h>=0&&h<=36?I(B(S)*S/(B(D[q][p])<<h)):0;
        add(p,v,S+x);
        add(v,p,ceildiv(B(S)*S,S+y));
      }
      for(int k=0;k<=n;k++)for(int u=0;u<=n;u++)for(int v=0;v<=n;v++){
        add(u,v,ceildiv(B(D[u][k])*D[k][v],S));
        if(u==v&&D[u][u]<S)return finish("\"ratio-empty\"");
      }
    }
    bool changed=false;
    for(int i=0;i<n;i++){
      int p=a[i],q=b[i],v=i+1;
      I x=S-D[v][p],y=D[p][v]-S;
      if(y<=0)return finish("\"ratio-empty\"");
      if(x>0)changed|=set(i,lg(B(D[p][q])*D[v][p],B(S)*x),true,13,0);
      changed|=set(i,std::max(0,-lg(B(y)*D[q][p],B(S)*S)),false,13,0);
    }
    if(changed)continue;
   }
'''
if __name__=='__main__':
    s=Path(sys.argv[1]).read_text();needle='   bool again=false;'
    if s.count(needle)!=1:raise ValueError('wrong producer')
    Path(sys.argv[2]).write_text(s.replace(needle,CXX+needle))
