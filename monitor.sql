--
-- PostgreSQL database dump
--

\restrict SIKf7CbkBYl6yIn1CbLEiPfzfj8zAT1ChM5BEMGfijuAjGZPwRr0J69xY4c2cmI

-- Dumped from database version 17.6 (Debian 17.6-0+deb13u1)
-- Dumped by pg_dump version 17.6 (Debian 17.6-0+deb13u1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: devices; Type: TABLE; Schema: public; Owner: starseek
--

CREATE TABLE public.devices (
    id integer NOT NULL,
    hostname text NOT NULL,
    last_check timestamp with time zone DEFAULT now(),
    status text DEFAULT 'unknown'::text
);


ALTER TABLE public.devices OWNER TO starseek;

--
-- Name: devices_id_seq; Type: SEQUENCE; Schema: public; Owner: starseek
--

CREATE SEQUENCE public.devices_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.devices_id_seq OWNER TO starseek;

--
-- Name: devices_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: starseek
--

ALTER SEQUENCE public.devices_id_seq OWNED BY public.devices.id;


--
-- Name: services; Type: TABLE; Schema: public; Owner: starseek
--

CREATE TABLE public.services (
    id integer NOT NULL,
    device_id integer NOT NULL,
    service_name text NOT NULL,
    port integer DEFAULT 0,
    status text,
    last_check timestamp with time zone DEFAULT now()
);


ALTER TABLE public.services OWNER TO starseek;

--
-- Name: services_id_seq; Type: SEQUENCE; Schema: public; Owner: starseek
--

CREATE SEQUENCE public.services_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.services_id_seq OWNER TO starseek;

--
-- Name: services_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: starseek
--

ALTER SEQUENCE public.services_id_seq OWNED BY public.services.id;


--
-- Name: devices id; Type: DEFAULT; Schema: public; Owner: starseek
--

ALTER TABLE ONLY public.devices ALTER COLUMN id SET DEFAULT nextval('public.devices_id_seq'::regclass);


--
-- Name: services id; Type: DEFAULT; Schema: public; Owner: starseek
--

ALTER TABLE ONLY public.services ALTER COLUMN id SET DEFAULT nextval('public.services_id_seq'::regclass);


--
-- Data for Name: devices; Type: TABLE DATA; Schema: public; Owner: starseek
--

COPY public.devices (id, hostname, last_check, status) FROM stdin;
5	bind	2025-11-15 17:45:22.744845+00	down
6	mx1	2025-11-15 17:34:14.542329+00	down
9	ansible	2025-11-24 16:36:01.789997+00	up
1	arthur	2025-11-24 16:36:01.951352+00	up
7	gitlab	2025-11-24 16:36:02.051238+00	up
3	pve	2025-11-24 16:36:02.509442+00	up
4	vault	2025-11-24 16:36:02.540732+00	up
8	rpi-lx	2025-11-24 16:36:02.891353+00	up
\.


--
-- Data for Name: services; Type: TABLE DATA; Schema: public; Owner: starseek
--

COPY public.services (id, device_id, service_name, port, status, last_check) FROM stdin;
17	8	sshd	2042	up	2025-11-24 16:36:01.536722+00
9	5	bind9	53	down	2025-11-15 17:45:22.50079+00
8	5	sshd	11110	down	2025-11-15 17:45:22.744845+00
12	6	sshd	1114	down	2025-11-15 17:32:45.181899+00
13	6	postfix	465	down	2025-11-15 17:33:08.758203+00
14	6	dovecot	993	down	2025-11-15 17:33:28.17918+00
11	6	nginx	80	down	2025-11-15 17:33:51.905597+00
10	6	sogo	443	down	2025-11-15 17:34:14.542329+00
15	7	sshd	1113	up	2025-11-24 16:36:01.787014+00
21	9	sshd	\N	up	2025-11-24 16:36:01.789997+00
22	8	wg-rpi	53863	up	2025-11-24 16:36:01.880612+00
1	1	sshd	10102	up	2025-11-24 16:36:01.951352+00
5	4	sshd	1116	up	2025-11-24 16:36:01.999476+00
2	3	sshd	2045	up	2025-11-24 16:36:02.00167+00
16	7	gitlab	443	up	2025-11-24 16:36:02.051238+00
18	8	unlocker	5000	up	2025-11-24 16:36:02.21914+00
4	3	firewall	\N	up	2025-11-24 16:36:02.250874+00
6	4	vault	80	up	2025-11-24 16:36:02.264685+00
3	3	nginx	443	up	2025-11-24 16:36:02.509442+00
7	4	privatebin	8080	up	2025-11-24 16:36:02.540732+00
19	8	ssh-nas	2046	up	2025-11-24 16:36:02.546242+00
20	8	SMB	445	up	2025-11-24 16:36:02.891353+00
\.


--
-- Name: devices_id_seq; Type: SEQUENCE SET; Schema: public; Owner: starseek
--

SELECT pg_catalog.setval('public.devices_id_seq', 9, true);


--
-- Name: services_id_seq; Type: SEQUENCE SET; Schema: public; Owner: starseek
--

SELECT pg_catalog.setval('public.services_id_seq', 22, true);


--
-- Name: devices devices_pkey; Type: CONSTRAINT; Schema: public; Owner: starseek
--

ALTER TABLE ONLY public.devices
    ADD CONSTRAINT devices_pkey PRIMARY KEY (id);


--
-- Name: services services_pkey; Type: CONSTRAINT; Schema: public; Owner: starseek
--

ALTER TABLE ONLY public.services
    ADD CONSTRAINT services_pkey PRIMARY KEY (id);


--
-- Name: services services_device_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: starseek
--

ALTER TABLE ONLY public.services
    ADD CONSTRAINT services_device_id_fkey FOREIGN KEY (device_id) REFERENCES public.devices(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict SIKf7CbkBYl6yIn1CbLEiPfzfj8zAT1ChM5BEMGfijuAjGZPwRr0J69xY4c2cmI