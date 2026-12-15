create table predictions (
    polled_at     timestamptz not null,
    trip_id       text        not null,
    stop_sequence int         not null,
    stop_id       text        not null,
    arrival_time  timestamptz not null,
    primary key (polled_at, trip_id, stop_sequence)
);

create table vehicles (
    polled_at     timestamptz not null,
    vehicle_label text        not null,
    trip_id       text,
    stop_id       text,
    status        text,
    primary key (polled_at, vehicle_label)
);
