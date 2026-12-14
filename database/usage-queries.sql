-- Owner-only reports. Run in the project's Supabase SQL Editor.
select count(*) as browsers from public.edurag_visitors;
select count(*) as visits from public.edurag_visits;
select count(*) as returning_browsers from public.edurag_usage where visits > 1;
select * from public.edurag_usage order by last_seen desc;
select date_trunc('day',started_at) as day,count(*) as calls,
 count(*) filter(where status='succeeded') as successful,
 sum(input_tokens) as input_tokens,sum(output_tokens) as output_tokens
from public.edurag_api_calls group by 1 order by 1 desc;
