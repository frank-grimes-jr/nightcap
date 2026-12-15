const assert=require('assert'),vm=require('vm'),fs=require('fs')
function node(){return {children:[],append(n){this.children.push(n)},replaceChildren(){this.children=[]},insertRow(){let n=node();this.append(n);return n},insertCell(){return this.insertRow()},get firstChild(){return this.children[0]},click(){this.onclick()}}}
const nodes={},document={createElement:node,querySelector(q){return nodes[q]??=node()}}
vm.runInNewContext(fs.readFileSync('Kunark-audit.html','utf8').split('<script>')[1].split('</script>')[0],{document})
assert.equal(nodes.tbody.children.length,148)
for(let b of nodes.nav.children){b.click();assert(nodes.tbody.children.length);nodes.thead.firstChild.firstChild.click()}
nodes.nav.firstChild.click();nodes.input.value='scaled mystic';nodes.input.oninput();assert.equal(nodes.tbody.children.length,8)
console.log('8 datasets, sort and filter passed')
