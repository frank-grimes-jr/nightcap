"""Public stdio smoke test. Temporary fixtures with no database profiles."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

async def smoke():
    server=Path(__file__).resolve().parents[1]/'server.py'
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        (root/'docs').mkdir()
        (root/'docs'/'fixture.md').write_text('Fixture for archived reports',encoding='utf8')
        params=StdioServerParameters(command=sys.executable,args=['-B',str(server)],env={
            'NIGHTCAP_WORKSPACE':temp,'NIGHTCAP_DB_CONFIG':str(root/'absent.json')})
        async with stdio_client(params) as streams, ClientSession(*streams) as session:
            await session.initialize()
            tools=(await session.list_tools()).tools
            assert {t.name for t in tools}=={'lookup_spell','lookup_item','lookup_npc','lookup_aa','lookup_quest_api','lookup_reload','search_eqemu','lookup_qa'}
            assert all(t.annotations.readOnlyHint for t in tools)
            async def ask(name,**args):
                result=await session.call_tool(name,args)
                assert not result.isError, name
                return json.loads(result.content[0].text)
            for env in ('local','production'):
                found=await ask('lookup_reload',changed='npc_types',environment=env)
                assert found['status']=='known' and not found['executed'] and not found['runtime_verified']
                assert found['guidance'][0]['changed']=='npc_types'
                assert 'saved' in found['guidance'][0]['apply'].lower()
                if env=='production':
                    assert 'WHOLE' in found['notes'][0]
                typo=await ask('lookup_reload',changed='npc_typ',environment=env)
                assert typo['status']=='unknown' and not typo['executed']
            assert (await ask('search_eqemu',query='archived',scope='docs'))['matches']
            assert (await ask('lookup_qa',criterion='DS-01'))['available'] is False
            for kind in ['aa','spell','npc','item']:
                assert (await ask('lookup_'+kind,query='1',environment='local'))['available'] is False
            print('Eight tools discovered. Read-only guidance, fixture search and unavailable profiles verified.')
if __name__=='__main__':
    asyncio.run(asyncio.wait_for(smoke(),timeout=45))
