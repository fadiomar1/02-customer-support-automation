import {NextRequest} from "next/server";
type Context={params:Promise<{path:string[]}>};
async function forward(req:NextRequest,ctx:Context){
 const route=(await ctx.params).path.join("/");
 const method=req.method;
 const valid=(method==="GET"&&/^(metrics|messages|messages\/[a-f0-9-]{36}|leads|knowledge|audit)$/.test(route))||(method==="POST"&&/^(webhooks\/inbound|messages\/[a-f0-9-]{36}\/(retry|review|assign))$/.test(route))||(method==="PUT"&&/^leads\/demo-[A-Za-z0-9_-]+$/.test(route));
 if(!valid)return new Response("Not found",{status:404});
 const host=req.headers.get("host")||"";
 if(!/^(127\.0\.0\.1|localhost):3001$/.test(host)||(method!=="GET"&&req.headers.get("origin")!=="http://"+host))return new Response("Forbidden",{status:403});
 const token=process.env.SUPPORTFLOW_TOKEN;
 if(!token)return Response.json({detail:"Configure server token with setup.ps1"},{status:503});
 try{
 const body=method==="GET"?undefined:await req.text();
 if(body&&body.length>8192)return new Response("Too large",{status:413});
 const upstream=await fetch((process.env.BACKEND_URL||"http://127.0.0.1:8001")+"/"+route+req.nextUrl.search,{method,body,headers:{Authorization:"Bearer "+token,"Content-Type":"application/json"},cache:"no-store",signal:AbortSignal.timeout(510000)});
 return new Response(upstream.body,{status:upstream.status,headers:{"Content-Type":upstream.headers.get("content-type")||"application/json","Cache-Control":"no-store"}});
 }catch{return Response.json({detail:"Backend unavailable or timed out. Check workflow status before retrying."},{status:503})}
}
export const GET=forward;export const POST=forward;export const PUT=forward;
