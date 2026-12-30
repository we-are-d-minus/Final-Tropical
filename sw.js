var C="wad-tropical-v2",F=["./","index.html","manifest.webmanifest","icon-192.png","icon-512.png","icon-maskable-512.png","apple-touch-icon.png"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(F.map(function(u){return new Request(u,{cache:"reload"})}))}).then(function(){return self.skipWaiting()}))});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(n){return n.indexOf("wad-tropical-")===0&&n!==C}).map(function(n){return caches.delete(n)}))}).then(function(){return self.clients.claim()}))});
/* النت الأول علشان التحديثات توصل، ولو مفيش نت (أو بطيء جداً) من النسخة المحفوظة */
self.addEventListener("fetch",function(e){var r=e.request;if(r.method!=="GET"||new URL(r.url).origin!==location.origin)return;
var net=fetch(r,{cache:"no-cache"});
e.waitUntil(net.then(function(res){if(!res.ok)return;var cp=res.clone();return caches.open(C).then(function(c){return c.put(r,cp)})}).catch(function(){}));
var saved=function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||(r.mode==="navigate"?caches.match("index.html"):undefined)})};
e.respondWith(new Promise(function(ok,no){var t=setTimeout(function(){saved().then(function(m){if(m)ok(m)})},5000);
net.then(function(res){clearTimeout(t);ok(res)},function(err){clearTimeout(t);saved().then(function(m){m?ok(m):no(err)})})}))});
