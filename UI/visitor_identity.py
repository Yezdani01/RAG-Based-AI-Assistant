import streamlit.components.v2 as components

browser_identity=components.component('edurag_browser_identity',js='''
export default function({setStateValue}) {
 let id;
 try {
  id=localStorage.getItem('edurag_visitor_v1');
  if(!id) {id=crypto.randomUUID();localStorage.setItem('edurag_visitor_v1',id);}
 } catch(e) {id=crypto.randomUUID();}
 setStateValue('browser_id',id);
}
''')
