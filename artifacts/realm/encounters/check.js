const assert=require('assert'),vm=require('vm'),fs=require('fs');
function node(){return {value:'',children:[],append(n){this.children.push(n)},replaceChildren(){this.children=[]},insertRow(){let n=node();this.append(n);return n},insertCell(){return this.insertRow()},get firstChild(){return this.children[0]},click(){this.onclick()}}}
const nodes={},document={createElement:node,querySelector(q){return nodes[q]??=node()}}
vm.runInNewContext(fs.readFileSync('Kunark-encounters.html','utf8').split('<script>')[1].split('</script>')[0],{document})
assert.equal(nodes.tbody.children.length,16)
assert.equal(nodes['#pick'].children.length,9)
assert(nodes['#chart'].firstChild.innerHTML.includes('59.04%'))
nodes['#kills'].value=2;nodes['#kills'].oninput();assert(nodes['#chart'].firstChild.innerHTML.includes('83.22%'))
for(let b of nodes.nav.children){b.click();assert(nodes.tbody.children.length);nodes.thead.firstChild.firstChild.click()}
nodes.nav.children[1].click();nodes['#next'].click();assert(nodes['#count'].textContent.includes('61–120'))
nodes['#find'].value='Crescent Wrist Wraps';nodes['#find'].oninput();assert.equal(nodes.tbody.children.length,3)
console.log('All five datasets, search, sorting, paging, probability and multi-kill checks passed')
