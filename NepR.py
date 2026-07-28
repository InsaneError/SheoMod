from telethon import events
from asyncio import sleep
from .. import loader, utils
from telethon.tl.functions.messages import MarkDialogUnreadRequest

@loader.tds
class NeprMod(loader.Module):
    strings = {'name': 'Nepr', 'developer': '@SheoMod'}
    
    async def client_ready(self, client, db):
        self.client = client
        self.db = db
        self.me = await client.get_me()
    
    @loader.command()
    async def nepr(self, message):
        await message.edit("...")
        
        try:
            dialogs = await self.client.get_dialogs()
            count = 0
            
            for dialog in dialogs:
                try:
                    if dialog.is_user and dialog.entity.id == self.me.id:
                        continue
                    
                    await self.client(MarkDialogUnreadRequest(
                        peer=dialog.entity,
                        unread=True
                    ))
                    count += 1
                    await sleep(0.1)
                    
                except Exception as e:
                    continue
            
            await message.edit(f"{count}")
            
        except Exception as e:
            await message.edit("0")
