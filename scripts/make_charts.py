"""Draws media/energy.png, media/reports.png and media/vocab.png.

Usage: python scripts/make_charts.py PATH_TO_lang_db
Needs matplotlib. The energy and reports figures are typed in from the results
recorded in those repositories. The vocab chart runs lang_db's own scheduler.
"""
import pathlib,sys
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
sys.dont_write_bytecode=True
sys.path.insert(0,str(pathlib.Path(sys.argv[1])/'widget_srs'))
import fsrs as F
plt.rcParams.update({'font.family':['Inter','DejaVu Sans'],'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#999','text.color':'#222','axes.labelcolor':'#444','xtick.color':'#444','ytick.color':'#444'})
A,B,G='#1f5fa8','#d9822b','#c9ccd3'
O=str(pathlib.Path(__file__).resolve().parent.parent/'media')+'/'
# energy: FINDINGS 2.6 and 2.10
f,a=plt.subplots(1,2,figsize=(12.8,8),dpi=150,gridspec_kw=dict(width_ratios=[1,1.55],wspace=.32,left=.08,right=.97,top=.8,bottom=.13))
a[0].bar([0,1],[.757,.001],color=[A,B],width=.6);a[0].set_xticks([0,1]);a[0].set_xticklabels(['Day-ahead\nprice','Imbalance\nspread']);a[0].set_ylim(0,1);a[0].set_ylabel('R² (west Denmark, DK1)');a[0].text(0,.775,'0.757',ha='center',fontsize=17,weight='bold');a[0].text(1,.02,'−0.003',ha='center',fontsize=17,weight='bold')
a[0].set_title('Same features, same model:\nthe price can be predicted, the spread cannot',loc='left',fontsize=15,pad=18)
x=range(4);w=.36;d1=[.372,.087,.014,-.0015];d2=[.619,.2,.013,-.0027]
a[1].bar([i-w/2 for i in x],d1,w,color=A,label='West (DK1)');a[1].bar([i+w/2 for i in x],d2,w,color='#8fb4dc',label='East (DK2)');a[1].axhline(0,color='#999',lw=1)
a[1].set_xticks(list(x));a[1].set_xticklabels(['15 min','1 hour','1 day','2 days']);a[1].set_ylabel('Autocorrelation of the spread');a[1].set_xlabel('How long ago the last known value was');a[1].legend(frameon=False,loc='upper right')
a[1].annotate('At least 12 hours old\nby the time bids are due',xy=(2.5,.02),xytext=(2.5,.2),ha='center',arrowprops=dict(arrowstyle='->',color='#444'))
a[1].set_title('Why: the signal is gone\nlong before bids are due',loc='left',fontsize=15,pad=18)
f.savefig(O+'energy.png');plt.close()
# reports: table_accuracy_100 / table_accuracy_long
n=['Full text','Full text,\nthinking','Retrieval','Retrieval,\nthinking','Claude\nOpus 5.5'][::-1];s=[96.0,96.0,96.0,95.7,99.3][::-1];l=[77.8,81.5,77.8,80.9,97.3][::-1]
f,a=plt.subplots(figsize=(12.8,8),dpi=150);f.subplots_adjust(left=.15,right=.95,top=.8,bottom=.12)
for i,(u,v) in enumerate(zip(s,l)):
    a.plot([v,u],[i,i],color=G,lw=5,zorder=1);a.scatter(u,i,s=190,color=A,zorder=2);a.scatter(v,i,s=190,color=B,zorder=2)
    a.text(u+.7,i,f'{u}',va='center',fontsize=15);a.text(v-.7,i,f'{v}',va='center',ha='right',fontsize=15)
a.set_yticks(range(5));a.set_yticklabels(n,fontsize=14);a.set_xlim(70,103);a.set_ylim(-.6,4.75);a.set_xlabel('Overall accuracy (%)');a.grid(axis='x',alpha=.25);a.spines['left'].set_visible(False);a.tick_params(axis='y',length=0)
a.text(96,4.45,'100 reports',color=A,ha='center',weight='bold');a.text(77.8,4.45,'10 long reports',color=B,ha='center',weight='bold')
a.set_title('The local model does well on typical reports\nbut loses accuracy on long ones',loc='left',fontsize=17,pad=22);f.savefig(O+'reports.png');plt.close()
# lang_db: run the project's own scheduler
f,a=plt.subplots(figsize=(12.8,8),dpi=150);f.subplots_adjust(left=.09,right=.96,top=.8,bottom=.12)
c=F.review({},3,0);t=0;iv=[]
for k in range(5):
    I=c['interval'];iv.append(I);xs=[I*j/80 for j in range(81)];a.plot([t+q for q in xs],[100*F.retrievability(q,c['stability']) for q in xs],color=A,lw=3)
    t+=I
    if t<250:a.plot([t,t],[90,100],color=G,lw=1.5,ls=':')
    a.scatter(t,100*F.retrievability(I,c['stability']),color=B,s=70,zorder=3)
    if k>=2:a.text(t-I/2,100.35,f'{I} days',ha='center',fontsize=14)
    c=F.review(c,3,I)
print('intervals',iv);a.set_ylim(86,101);a.set_xlabel('Days since the word was added');a.set_ylabel('Chance of remembering (%)');a.axhline(90,color=B,lw=1,ls='--');a.text(0,88.9,'Next review happens when recall drops to 90%',color='#a85c12')
a.set_title('Each successful review pushes the next one further away',loc='left',fontsize=17,pad=22);f.savefig(O+'vocab.png')
