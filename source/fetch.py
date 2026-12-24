import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.parquet as pq, os, sys, time
fs.initialize_s3(fs.S3LogLevel.Error)
s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
th={'building':'buildings','building_part':'buildings','segment':'transportation','connector':'transportation','land_use':'base','water':'base','land':'base','infrastructure':'base','place':'places'}
x0,y0,x1,y1=-74.06,40.675,-73.90,40.885
for t in sys.argv[1:]:
    a=time.time()
    d=ds.dataset(f'overturemaps-us-west-2/release/2026-12-16.0/theme={th[t]}/type={t}/',filesystem=s,format='parquet')
    f=(pc.field('bbox','xmin')<x1)&(pc.field('bbox','xmax')>x0)&(pc.field('bbox','ymin')<y1)&(pc.field('bbox','ymax')>y0)
    tb=d.to_table(filter=f); pq.write_table(tb,f'raw/{t}.parquet'); print(t,tb.num_rows,tb.column_names,int(time.time()-a),flush=True)
