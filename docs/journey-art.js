window.journeyLabels=['Manual','Skill','Plugin','Agent','Coordinator','Agent fleet']
window.journeyArt=function art(n){
 const dot=(x,y,r=5,c='#83decc')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="#0b2433" stroke="${c}" stroke-width="2.4"/>`
 const gold='#f8c979'
 const box=(x,y)=>`<rect x="${x-13}" y="${y-11}" width="26" height="22" rx="5" fill="#103b45" stroke="${gold}"/><circle cx="${x-5}" cy="${y}" r="1.5" fill="${gold}"/><circle cx="${x+5}" cy="${y}" r="1.5" fill="${gold}"/>`
 const sketches=[
 '<path d="M19 21h62q6 0 6 6v31q0 6-6 6H48L30 77V64H19q-6 0-6-6V27q0-6 6-6Z"/><path stroke="#f8c979" d="m29 34 9 8-9 8m19 0h16"/>',
 '<path d="M29 19h43v53H29zM23 25h-3v54h43v-2M41 32h19M41 43h19"/><path stroke="#f8c979" d="m40 55 6 6 13-12"/>',
 '<path d="M18 36h23v24H18zm43 0h23v24H61zM41 43h20M41 53h20M12 44h6m-6 8h6m66-8h6m-6 8h6"/><path stroke="#f8c979" d="M50 43V22m0 31v20"/>'+dot(50,18,5,gold)+dot(50,77,5,gold),
 '<path d="M50 33V19M37 43H24v23m39-23h13v23M50 54v18"/>'+dot(50,15,4,gold)+box(50,43)+dot(24,72)+dot(50,77)+dot(76,72),
 '<path d="M50 28v16M16 65V44h68v21M50 44v21"/>'+box(50,19)+[16,50,84].map(x=>dot(x,70,9)).join(''),
 '<path d="M50 27v13M11 58V40h78v18M37 40v18m26-18v18M11 63v14h78V63m-52 0v14m26-14v14"/>'+box(50,17)+[11,37,63,89].map(x=>dot(x,60,7)).join('')+dot(50,77,7,gold)]
 return `<svg aria-hidden="true" viewBox="0 0 100 92" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">${sketches[n]}</svg>`
}
