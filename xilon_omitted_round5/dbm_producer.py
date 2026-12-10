"""C++ producer for necessary normalized mantissa difference bounds."""
import sys
from pathlib import Path
CXX=r'''
   if(joint_search){
    using I=long long;
    const I U=1LL<<40, INF=1LL<<60;
    const int root=n+1,size=n+2;
    I D[13][13],A[12],B[12];
    auto add=[&](int a,int b,I c){D[a][b]=std::min(D[a][b],c);};
    auto lg=[](I a,I b){
     int t=__builtin_clzll(b)-__builtin_clzll(a);
     return t-int(t>=0?(__int128(a)<(__int128(b)<<t)):((__int128(a)<<-t)<__int128(b)));
    };
    for(int u=0;u<size;u++)for(int v=0;v<size;v++)D[u][v]=(u==v?0:INF);
    for(int v=0;v<=n;v++){
     A[v]=U<<(int(v>=j)+int(v>=n)); B[v]=v?2*A[v]:U;
     if(v)add(v,v-1,0);
    }
    for(int pass=0;pass<2;pass++){
     for(int v=0;v<=n;v++){add(root,v,B[v]);add(v,root,-A[v]);}
     for(int i=0;i<n;i++){
      int p=a[i],q=b[i],v=i+1,h=hi[i],l=lo[i];
      I up=l>46?I(B[q]>0):((B[q]+((1LL<<l)-1))>>l);
      I dn=h<0||h>46?0:A[q]>>h;
      add(p,v,up);add(v,p,-dn);
     }
     for(int k=0;k<size;k++)for(int u=0;u<size;u++)if(D[u][k]<INF)
      for(int v=0;v<size;v++)if(D[k][v]<INF){
       add(u,v,D[u][k]+D[k][v]);
       if(u==v&&D[u][u]<0)return finish("\"transport-dbm-empty\"");
      }
     for(int u=0;u<size;u++)if(D[u][u]<0)return finish("\"transport-dbm-empty\"");
     for(int v=0;v<=n;v++){A[v]=-D[v][root];B[v]=D[root][v];}
    }
    bool changed=false;
    for(int i=0;i<n;i++){
     int p=a[i],q=b[i],v=i+1;
     I x=-D[v][p],y=D[p][v];
     if(y<=0)return finish("\"transport-dbm-empty\"");
     if(x>0)changed|=set(i,lg(B[q],x),true,12,0);
     changed|=set(i,std::max(0,-lg(y,A[q])),false,12,0);
    }
    if(changed)continue;
   }
'''
if __name__=='__main__':
    raw=Path(sys.argv[1]).read_text();old='   bool again=false;'
    if raw.count(old)!=1:raise ValueError('missing hook')
    Path(sys.argv[2]).write_text(raw.replace(old,CXX+old))
