create view predictions as select * from 'data/predictions.csv';
create view vehicles as select * from 'data/vehicles.csv';
create view stops as select * from read_csv('data/gtfs/stops.txt');
create view stop_times as select * from read_csv('data/gtfs/stop_times.txt', all_varchar = true);

select * from predictions limit 10;
select * from vehicles limit 10;

select count(distinct polled_at) as polls, count(*) as rows from predictions;
-- 21 polls, 3234 rows.

select count(*) from predictions where arrival_time < polled_at;
-- 860 (27%).

select status, count(*) from vehicles group by status;
-- IN_TRANSIT_TO 158, STOPPED_AT 10.

select vehicle_label, stop_name, count(*) as polls
from vehicles
join stops using (stop_id)
where status = 'STOPPED_AT'
group by vehicle_label, stop_name;
-- 7 of 8.
select stop_name, to_timestamp(p.arrival_time) as predicted, st.arrival_time as scheduled
from predictions p
join stop_times st on st.trip_id = p.trip_id and st.stop_sequence::int = p.stop_sequence
join stops s on s.stop_id = p.stop_id
where p.polled_at = (select max(polled_at) from predictions)
  and p.arrival_time > p.polled_at
order by predicted;
-- buses were 0-13 min late.
