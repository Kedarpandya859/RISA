import pandas as pd, json
import sys
f=sys.argv[1] if len(sys.argv)>1 else 'Sponsor_Dataset_1.xlsx'
x=pd.read_excel(f,sheet_name=None)
def ts(v):
    if pd.isna(v): return None
    return pd.Timestamp(v).strftime('%Y-%m-%dT%H:%M:%S')
def recs(df,cols,tcols=()):
    out=[]
    for r in df[cols].itertuples(index=False):
        d={}
        for c,v in zip(cols,r):
            if c in tcols: d[c]=ts(v)
            elif isinstance(v,float) and pd.isna(v): d[c]=None
            elif hasattr(v,'item'): d[c]=v.item()
            else: d[c]=v
        out.append(d)
    return out
raw={k:len(v) for k,v in x.items()}
I=x['Sponsor interactions']; Q=x['Brand qualification']; H=x['Opportunity history']
dq={'interactions_raw':len(I),'interactions_dedup':I.interaction_id.nunique(),
    'qualification_raw':len(Q),'qualification_dedup':Q.history_id.nunique(),
    'opp_history_raw':len(H),'opp_history_dedup':H.history_id.nunique()}
# verify duplicates identical
for df,k in [(I,'interaction_id'),(Q,'history_id'),(H,'history_id')]:
    d=df[df.duplicated(k,keep=False)]
    assert len(d.drop_duplicates())==d[k].nunique(), 'non-identical dup '+k
I=I.drop_duplicates('interaction_id'); Q=Q.drop_duplicates('history_id'); H=H.drop_duplicates('history_id')
ev=x['Event'].iloc[0]
team={}
for df in [x['Brands'],x['Sponsor campaigns'],H]:
    for a,b in df[['owner_id','owner_name']].drop_duplicates().itertuples(index=False): team[a]=b
data={
 'meta':{'event_name':ev.event_name,'history_start':ts(ev.history_start)[:10],'history_end':ts(ev.history_end)[:10],
   'event_starts_at':ts(ev.event_starts_at),'event_ends_at':ts(ev.event_ends_at),'timezone':ev.timezone,'currency':ev.currency,
   'source':'CampusFest 2025 Sponsor Dataset (fictional, synthetic). Exact duplicate rows from import retries removed by stable ID.','data_quality':dq},
 'team':[{'owner_id':k,'owner_name':v} for k,v in sorted(team.items())],
 'targets':recs(x['Targets'],['effective_at','qualified_brands_goal','confirmed_partnerships_goal','target_version'],('effective_at',)),
 'campaigns':recs(x['Sponsor campaigns'],['sponsor_campaign_id','campaign_name','channel','objective','audience','owner_id','owner_name','planned_start_at','planned_end_at','created_at'],('planned_start_at','planned_end_at','created_at')),
 'brands':recs(x['Brands'],['brand_id','brand_name','industry','owner_id','owner_name','created_at'],('created_at',)),
 'contacts':recs(x['Sponsor contacts'],['contact_id','contact_name','job_title','brand_id','created_at'],('created_at',)),
 'interactions':recs(I.sort_values('occurred_at'),['interaction_id','attempt_id','origin_interaction_id','brand_id','contact_id','sponsor_campaign_id','channel','event_type','outcome','occurred_at','owner_id'],('occurred_at',)),
 'qualification_history':recs(Q.sort_values('effective_at'),['history_id','brand_id','qualification_status','reason','sponsor_campaign_id','effective_at'],('effective_at',)),
 'opportunities':recs(x['Partner opportunities'],['opportunity_id','opportunity_name','brand_id','primary_contact_id','sponsor_campaign_id','support_type','created_at'],('created_at',)),
 'opportunity_history':recs(H.sort_values('effective_at'),['history_id','opportunity_id','brand_id','stage','proposed_value_inr','confirmed_value_inr','owner_id','effective_at'],('effective_at',)),
 'activations':recs(x['Sponsor activations'],['activation_id','brand_id','opportunity_id','attendee_campaign_name','attendee_campaign_id','linked_at'],('linked_at',)),
 'sim':{
   'note':'SIMULATED / ASSUMED values. Not in the source dataset. Shown with a "sim" tag in the app.',
   'campaign_budget_2025':{'SC01':{'budget_inr':20000,'spend_inr':18000},'SC02':{'budget_inr':10000,'spend_inr':8000},'SC03':{'budget_inr':25000,'spend_inr':22000},'SC04':{'budget_inr':15000,'spend_inr':15000},'SC05':{'budget_inr':20000,'spend_inr':19000},'SC06':{'budget_inr':8000,'spend_inr':6000}},
   'assumptions':{'cash_share_of_value':0.9,'paid_before_fest':0.9,'stale_days':5,'cash_goal_inr':3240000,'prior_win_warm':0.75,'prior_win_cold':0.2,'min_sample':5},
   'plan_sources':[
     {'id':'ren','name':'Renewals (2025 cash partners)','bet':'B2','prospects':20,'meet':0.80,'prop':0.90,'win':0.55,'avg_inr':100000},
     {'id':'warm','name':'Warm intros','bet':'B3','prospects':36,'meet':0.80,'prop':0.85,'win':0.75,'avg_inr':92000},
     {'id':'inb','name':'Inbound form','bet':'B4','prospects':22,'meet':0.75,'prop':0.85,'win':0.75,'avg_inr':95000},
     {'id':'anc','name':'Anchor tier','bet':'B5','prospects':10,'meet':0.40,'prop':0.75,'win':0.25,'avg_inr':400000},
     {'id':'cold','name':'Cold, ICP test','bet':'B5','prospects':60,'meet':0.18,'prop':0.80,'win':0.20,'avg_inr':60000}],
   'bets':[
     {'id':'B1','rank':1,'name':'Deal SLA + pay-to-lock','what':'Proposal within 48h, no deal idle 5+ days. Pay link, 50% at signing, discount for full upfront','budget_inr':0,'person_weeks':2,'weeks':'Wk 0-1, then daily','cash_base_inr':313000,'cash_stretch_inr':486000,'confidence':0.9,
      'kpi':'Qualified brands with a proposal (%)','kpi_source':'computed','scale_at':85,'stop_below':60,'direction':'higher'},
     {'id':'B2','rank':2,'name':'Renewals + results pack','what':'Show 2025 partners what they got (2,050 verified visitors); early price lock','budget_inr':15000,'person_weeks':4,'weeks':'Wk 1-5','cash_base_inr':642000,'cash_stretch_inr':956000,'confidence':0.6,
      'kpi':'2025 cash partners renewed (%)','kpi_source':'manual','kpi_value':None,'scale_at':40,'stop_below':15,'direction':'higher'},
     {'id':'B3','rank':3,'name':'Warm intro engine','what':'Ask alumni, partners and creators for 2 intros each; thank them with passes','budget_inr':40000,'person_weeks':6,'weeks':'Wk 1-8','cash_base_inr':342000,'cash_stretch_inr':850000,'confidence':0.8,
      'kpi':'Intro brands reaching a meeting (%)','kpi_source':'computed','scale_at':70,'stop_below':40,'direction':'higher'},
     {'id':'B4','rank':4,'name':'Inbound page','what':'A sponsor page with audience data and past case studies, shared on LinkedIn','budget_inr':50000,'person_weeks':4,'weeks':'Wk 1-9','cash_base_inr':184000,'cash_stretch_inr':449000,'confidence':0.6,
      'kpi':'Inbound brands qualified (%)','kpi_source':'computed','scale_at':60,'stop_below':30,'direction':'higher'},
     {'id':'B5','rank':5,'name':'Price tiers + anchor','what':'Starter ₹40k (also our 60-brand cold test), Core ₹90k, Anchor ₹4–5L','budget_inr':30000,'person_weeks':5,'weeks':'Wk 2-8, gate Wk 6','cash_base_inr':327000,'cash_stretch_inr':874000,'confidence':0.3,
      'kpi':'Anchor proposals sent (count)','kpi_source':'manual','kpi_value':None,'scale_at':1,'stop_below':1,'direction':'higher'}],
   'seed_tasks':[
     {'title':'Create proposals for qualified brands with no opportunity','owner_id':'T01','due':'2025-04-22','status':'todo','priority':'high','link_type':'bet','link_id':'B1','source':'seed'},
     {'title':'Rebalance Kabir Shah\'s 126-brand list across owners','owner_id':'T02','due':'2025-04-24','status':'todo','priority':'high','link_type':'campaign','link_id':'SC01','source':'seed'},
     {'title':'Draft 2025 results pack for renewals (verified visitors, activations)','owner_id':'T05','due':'2025-04-28','status':'doing','priority':'medium','link_type':'bet','link_id':'B2','source':'seed'},
     {'title':'Pause Past Conversation Revival emails (44 sends, 0 deals)','owner_id':'T02','due':'2025-04-21','status':'todo','priority':'medium','link_type':'campaign','link_id':'SC06','source':'seed'}]
 }
}
data['meta']['activation_note']='Activations record an association with an attendee campaign; they do not prove incremental visitors.'
js=json.dumps(data,ensure_ascii=False,separators=(',',':'))
open('data.json','w').write(js)
print(len(js), dq, data['team'])
