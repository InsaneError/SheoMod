# -*- coding: utf-8 -*-
from telethon import events
from telethon.tl.functions.messages import GetDialogFiltersRequest
from telethon.tl.functions.messages import UpdateDialogFilterRequest
from .. import loader, utils

@loader.tds
class FoldersMod(loader.Module):
    """Управление папками с чатами"""
    strings = {'name': 'InsFolders'}

    async def client_ready(self, client, db):
        self.client = client
        self.db = db

    async def _get_folders(self):
        """Получить список папок"""
        result = await self.client(GetDialogFiltersRequest())
        return result.filters if hasattr(result, 'filters') else []

    @loader.command()
    async def f(self, m):
        """Показать все папки"""
        try:
            folders = await self._get_folders()
            if not folders:
                return await m.edit("папки не найдены")
            
            result = ["список папок:"]
            for i, folder in enumerate(folders, 1):
                count = len(folder.include_peers) if hasattr(folder, 'include_peers') and folder.include_peers else 0
                result.append(f"{i}. {folder.title} (ID: {folder.id}) - {count} чатов")
            
            await m.edit("\n".join(result))
        except Exception as e:
            await m.edit(f"ошибка: {e}")

    @loader.command()
    async def finfo(self, m):
        """Информация о папке (ответьте на сообщение из папки или укажите ID)"""
        args = utils.get_args_raw(m)
        
        try:
            folders = await self._get_folders()
            folder = None
            
            if args:
                try:
                    folder_id = int(args)
                    folder = next((f for f in folders if f.id == folder_id), None)
                except:
                    folder = next((f for f in folders if args.lower() in f.title.lower()), None)
            else:
                reply = await m.get_reply_message()
                if reply:
                    chat_id = reply.chat_id
                    for f in folders:
                        if hasattr(f, 'include_peers') and f.include_peers:
                            for peer in f.include_peers:
                                if hasattr(peer, 'channel_id') and peer.channel_id == chat_id:
                                    folder = f
                                    break
                                elif hasattr(peer, 'user_id') and peer.user_id == chat_id:
                                    folder = f
                                    break
                                elif hasattr(peer, 'chat_id') and peer.chat_id == chat_id:
                                    folder = f
                                    break
                            if folder:
                                break
                    if not folder:
                        return await m.edit("папка для этого чата не найдена")
                else:
                    return await m.edit("укажите ID папки или ответьте на сообщение из папки")
            
            if not folder:
                return await m.edit("папка не найдена")
            
            result = [
                f"название: {folder.title}",
                f"ID: {folder.id}"
            ]
            
            if hasattr(folder, 'include_peers') and folder.include_peers:
                result.append(f"чатов: {len(folder.include_peers)}")
                chats = []
                for i, peer in enumerate(folder.include_peers[:10], 1):
                    try:
                        entity = await self.client.get_entity(peer)
                        name = entity.title if hasattr(entity, 'title') and entity.title else entity.first_name
                        chats.append(f"  {i}. {name}")
                    except:
                        chats.append(f"  {i}. {peer}")
                result.extend(chats)
                if len(folder.include_peers) > 10:
                    result.append(f"  ... и еще {len(folder.include_peers) - 10}")
            
            await m.edit("\n".join(result))
        except Exception as e:
            await m.edit(f"ошибка: {e}")

    @loader.command()
    async def fchats(self, m):
        """Показать все чаты в папке"""
        args = utils.get_args_raw(m)
        if not args:
            return await m.edit("укажите ID или название папки")
        
        try:
            folders = await self._get_folders()
            
            try:
                folder_id = int(args)
                folder = next((f for f in folders if f.id == folder_id), None)
            except:
                folder = next((f for f in folders if args.lower() in f.title.lower()), None)
            
            if not folder:
                return await m.edit("папка не найдена")
            
            if not hasattr(folder, 'include_peers') or not folder.include_peers:
                return await m.edit("в папке нет чатов")
            
            result = [f"чаты в папке '{folder.title}':"]
            for i, peer in enumerate(folder.include_peers, 1):
                try:
                    entity = await self.client.get_entity(peer)
                    name = entity.title if hasattr(entity, 'title') and entity.title else entity.first_name
                    result.append(f"{i}. {name}")
                except:
                    result.append(f"{i}. {peer}")
            
            await m.edit("\n".join(result))
        except Exception as e:
            await m.edit(f"ошибка: {e}")

    @loader.command()
    async def fadd(self, m):
        """Добавить текущий чат в папку"""
        args = utils.get_args_raw(m)
        if not args:
            return await m.edit("укажите ID или название папки")
        
        try:
            folders = await self._get_folders()
            
            try:
                folder_id = int(args)
                folder = next((f for f in folders if f.id == folder_id), None)
            except:
                folder = next((f for f in folders if args.lower() in f.title.lower()), None)
            
            if not folder:
                return await m.edit("папка не найдена")
            
            chat = await m.get_chat()
            
            from telethon.tl.types import InputPeerChannel, InputPeerUser, InputPeerChat
            
            peer = None
            if hasattr(chat, 'id'):
                if hasattr(chat, 'broadcast') and chat.broadcast:
                    peer = InputPeerChannel(chat.id, 0)
                elif hasattr(chat, 'participants_count') and chat.participants_count:
                    peer = InputPeerChat(chat.id)
                else:
                    peer = InputPeerUser(chat.id, 0)
            
            if not peer:
                return await m.edit("не удалось определить тип чата")
            
            if not hasattr(folder, 'include_peers'):
                folder.include_peers = []
            
            if peer not in folder.include_peers:
                folder.include_peers.append(peer)
                
                await self.client(UpdateDialogFilterRequest(
                    id=folder.id,
                    filter=folder
                ))
                
                chat_name = chat.title if hasattr(chat, 'title') and chat.title else chat.first_name
                await m.edit(f"чат '{chat_name}' добавлен в папку '{folder.title}'")
            else:
                await m.edit("чат уже в этой папке")
                
        except Exception as e:
            await m.edit(f"ошибка: {e}")

    @loader.command()
    async def fremove(self, m):
        """Удалить текущий чат из папки"""
        args = utils.get_args_raw(m)
        if not args:
            return await m.edit("укажите ID или название папки")
        
        try:
            folders = await self._get_folders()
            
            try:
                folder_id = int(args)
                folder = next((f for f in folders if f.id == folder_id), None)
            except:
                folder = next((f for f in folders if args.lower() in f.title.lower()), None)
            
            if not folder:
                return await m.edit("папка не найдена")
            
            if not hasattr(folder, 'include_peers') or not folder.include_peers:
                return await m.edit("в папке нет чатов")
            
            chat = await m.get_chat()
            
            from telethon.tl.types import InputPeerChannel, InputPeerUser, InputPeerChat
            
            peer = None
            if hasattr(chat, 'id'):
                if hasattr(chat, 'broadcast') and chat.broadcast:
                    peer = InputPeerChannel(chat.id, 0)
                elif hasattr(chat, 'participants_count') and chat.participants_count:
                    peer = InputPeerChat(chat.id)
                else:
                    peer = InputPeerUser(chat.id, 0)
            
            if not peer:
                return await m.edit("не удалось определить тип чата")
            
            if peer in folder.include_peers:
                folder.include_peers.remove(peer)
                
                await self.client(UpdateDialogFilterRequest(
                    id=folder.id,
                    filter=folder
                ))
                
                chat_name = chat.title if hasattr(chat, 'title') and chat.title else chat.first_name
                await m.edit(f"чат '{chat_name}' удален из папки '{folder.title}'")
            else:
                await m.edit("чат не найден в этой папке")
                
        except Exception as e:
            await m.edit(f"ошибка: {e}")

    @loader.command()
    async def fcreate(self, m):
        """Создать новую папку"""
        args = utils.get_args_raw(m)
        if not args:
            return await m.edit("укажите название папки")
        
        try:
            from telethon.tl.types import DialogFilter
            
            folders = await self._get_folders()
            new_id = 1
            for f in folders:
                if f.id >= new_id:
                    new_id = f.id + 1
            
            new_filter = DialogFilter(
                id=new_id,
                title=args,
                pinned_peers=[],
                include_peers=[],
                exclude_peers=[]
            )
            
            await self.client(UpdateDialogFilterRequest(
                id=new_filter.id,
                filter=new_filter
            ))
            
            await m.edit(f"папка '{args}' создана (ID: {new_filter.id})")
        except Exception as e:
            await m.edit(f"ошибка: {e}")

    @loader.command()
    async def fdelete(self, m):
        """Удалить папку"""
        args = utils.get_args_raw(m)
        if not args:
            return await m.edit("укажите ID или название папки")
        
        try:
            folders = await self._get_folders()
            
            try:
                folder_id = int(args)
                folder = next((f for f in folders if f.id == folder_id), None)
            except:
                folder = next((f for f in folders if args.lower() in f.title.lower()), None)
            
            if not folder:
                return await m.edit("папка не найдена")
            
            await self.client(UpdateDialogFilterRequest(
                id=folder.id,
                filter=None
            ))
            
            await m.edit(f"папка '{folder.title}' удалена")
        except Exception as e:
            await m.edit(f"ошибка: {e}")

    async def on_unload(self):
        pass
