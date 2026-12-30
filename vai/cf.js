/* Contatore dei clic verso i negozi.
   Quando Brice crea l'account Cloudflare Web Analytics, qui va il suo token:
   basta cambiare TOKEN e tutte le pagine vai/ iniziano a contare. */
var TOKEN="";
if(TOKEN){var s=document.createElement("script");s.defer=true;s.src="https://static.cloudflareinsights.com/beacon.min.js";s.setAttribute("data-cf-beacon",JSON.stringify({token:TOKEN}));document.head.appendChild(s);}
