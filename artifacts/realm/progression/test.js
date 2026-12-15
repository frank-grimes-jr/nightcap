const fs=require("fs"),assert=require("assert");
const src=fs.readFileSync("artifacts/realm/progression/Kunark-gear.html","utf8").split("<script>")[1].split("</script>")[0];
const elem=()=>({value:"",append(){},replaceChildren(){},insertCell(){return elem()}});
let els={};const document={getElementById(id){return els[id]??=elem()},createElement:elem,createDocumentFragment:elem};
document.getElementById("group").value="All items";document.getElementById("tier").value="Ascended";
eval(src);
function check(n){assert.equal(els.total.textContent,n+" results")}
check(985);els.group.value="VP";els.group.onchange();check(55);els.group.value="Three bosses";els.group.onchange();check(44);els.query.value="Trakanon";els.query.oninput();check(16);els.query.value="";els.group.value="Normal only";els.group.onchange();check(61);
console.log("5 report checks passed")


