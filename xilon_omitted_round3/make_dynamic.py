"""Generate the GMP producer extension; independent Python checks each cut."""
import argparse
from pathlib import Path
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('source',type=Path);a.add_argument('output',type=Path);o=a.parse_args()
    raw=o.source.read_text()
    h='   bool again=false;'
    u='''   if(joint_search){
    const long long zinf=1000000000;
    long long G[12][12];
    for(int u=0;u<=n;++u)for(int v=0;v<=n;++v)G[u][v]=(u==v?0:zinf);
    bool zero[11]={};
    for(int i=0;i<n;++i)for(int v=a[i]+1;v<=i;++v)zero[v]=true;
    for(int i=0;i<n;++i){
     G[i+1][i]=std::min(G[i+1][i],-static_cast<long long>(a[i]==i&&b[i]==i));
     if(zero[i])G[i][i+1]=std::min(G[i][i+1],0LL);
     if(hi[i]>=0)G[b[i]+1][i+1]=std::min(G[b[i]+1][i+1],static_cast<long long>(hi[i]));
     G[i+1][b[i]]=std::min(G[i+1][b[i]],-static_cast<long long>(lo[i]));
    }
    for(int w=0;w<=n;++w)for(int u=0;u<=n;++u)if(G[u][w]<zinf)
     for(int v=0;v<=n;++v)if(G[w][v]<zinf)
      G[u][v]=std::min(G[u][v],G[u][w]+G[w][v]);
    for(int i=0;i<=n;++i)if(G[i][i]<0)return finish("\\"physical-cycle\\"");
    bool changed=false;
    for(int i=0;i<n;++i){
     if(G[b[i]][i+1]<zinf)changed|=set(i,int(G[b[i]][i+1]),true,10,0);
     if(G[i+1][b[i]+1]<zinf)changed|=set(i,int(-G[i+1][b[i]+1]),false,10,0);
    }
    if(changed)continue;
   }
'''
    if raw.count(h)!=1:raise ValueError('producer anchor changed')
    o.output.write_text(raw.replace(h,u+h))
