import React, { createContext, useContext, useState, useEffect, useCallback, ReactNode } from 'react';
import Papa from 'papaparse';
import { chatApi } from '../services/api';
import { Chat, Message, ChatContextType } from '../types';
import { useAuth } from './AuthContext';

const ChatContext = createContext<ChatContextType | undefined>(undefined);

interface ChatProviderProps {
  children: ReactNode;
}

export const ChatProvider: React.FC<ChatProviderProps> = ({ children }) => {
  const [chats, setChats] = useState<Chat[]>([]);
  const [selectedChat, setSelectedChat] = useState<Chat | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { isAuthenticated } = useAuth();

  const fetchChats = useCallback(async (): Promise<void> => {
    if (!isAuthenticated) return;
    
    try {
      setLoading(true);
      setError(null);
      const fetchedChats = await chatApi.getChats();
      setChats(fetchedChats);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch chats');
    } finally {
      setLoading(false);
    }
  }, [isAuthenticated]);

  const createChat = async (): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      
      // Clear selection and messages to show welcome screen
      setSelectedChat(null);
      setMessages([]);
      
      // Fetch latest chats to ensure the list is up-to-date
      await fetchChats();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create chat');
    } finally {
      setLoading(false);
    }
  };

  const createChatAndSend = async (message: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      
      // Create new chat
      const newChat = await chatApi.createChat();
      
      // Add to chats list at the beginning
      setChats(prev => [newChat, ...prev]);
      
      // Set as selected chat and clear any previous messages
      setSelectedChat(newChat);
      setMessages([]);
      
      // Send the first message
      const userMessage: Message = {
        id: `temp-${Date.now()}`,
        chat_id: newChat.id,
        role: 'user',
        content: message,
        content_type: 'text',
        timestamp: new Date().toISOString(),
      };

      // Optimistic update to show the user message immediately
      setMessages([userMessage]);

      // Send message to API
      const response = await chatApi.sendMessage(newChat.id, message);
      
      // Process response for CSV data
      let processedResponse = response;
      if (response.content_type === 'csv' && response.content) {
        try {
          const parsed = Papa.parse(response.content, { 
            header: true, 
            skipEmptyLines: true 
          });
          processedResponse = { ...response, csv_data: parsed.data };
        } catch (parseError) {
          console.error('Failed to parse CSV:', parseError);
        }
      }

      // Update messages with real IDs and add the assistant response
      setMessages([
        { ...userMessage, id: `${Date.now()}-user` },
        processedResponse
      ]);

      // Update chat name with the message content (truncate if too long)
      const chatName = message.length > 50 ? message.substring(0, 47) + '...' : message;
      try {
        await chatApi.renameChat(newChat.id, chatName);
        
        // Update the chat in our state
        const updatedChat = { ...newChat, name: chatName, updated_at: new Date().toISOString() };
        setSelectedChat(updatedChat);
        
        // Update the chat in the chats list
        setChats(prev => prev.map(chat => 
          chat.id === newChat.id ? updatedChat : chat
        ));
      } catch (renameError) {
        console.error('Failed to auto-rename chat:', renameError);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create chat and send message');
    } finally {
      setLoading(false);
    }
  };

  const selectChat = async (chatId: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      
      // Find the chat in our current list
      const chat = chats.find(c => c.id === chatId);
      if (!chat) {
        throw new Error('Chat not found');
      }
      
      // Always ensure we're showing chat messages, not welcome screen
      setSelectedChat(chat);
      
      // Fetch the messages for this chat
      const chatMessages = await chatApi.getChatMessages(chatId);
      
      // Process messages to parse CSV data
      const processedMessages = chatMessages.map(message => {
        if (message.content_type === 'csv' && message.content) {
          try {
            const parsed = Papa.parse(message.content, { 
              header: true, 
              skipEmptyLines: true 
            });
            return { ...message, csv_data: parsed.data };
          } catch (parseError) {
            console.error('Failed to parse CSV:', parseError);
            return message;
          }
        }
        return message;
      });
      
      // Update the messages state
      setMessages(processedMessages);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load chat');
      console.error('Error loading chat:', err);
    } finally {
      setLoading(false);
    }
  };

  const sendMessage = async (content: string): Promise<void> => {
    if (!selectedChat) return;

    const userMessage: Message = {
      id: `temp-${Date.now()}`,
      chat_id: selectedChat.id,
      role: 'user',
      content,
      content_type: 'text',
      timestamp: new Date().toISOString(),
    };

    // Optimistic update
    setMessages(prev => [...prev, userMessage]);

    try {
      setLoading(true);
      setError(null);
      
      const response = await chatApi.sendMessage(selectedChat.id, content);
      
      // Process response for CSV data
      let processedResponse = response;
      if (response.content_type === 'csv' && response.content) {
        try {
          const parsed = Papa.parse(response.content, { 
            header: true, 
            skipEmptyLines: true 
          });
          processedResponse = { ...response, csv_data: parsed.data };
        } catch (parseError) {
          console.error('Failed to parse CSV:', parseError);
        }
      }

      // Replace temp user message and add assistant response
      setMessages(prev => {
        const filteredMessages = prev.filter(msg => msg.id !== userMessage.id);
        return [...filteredMessages, 
          { ...userMessage, id: `${Date.now()}-user` },
          processedResponse
        ];
      });

      // If this is the first message and chat has default name, update chat name
      const isFirstMessage = messages.length === 0;
      const hasDefaultName = selectedChat.name === 'New Chat';
      
      if (isFirstMessage && hasDefaultName) {
        // Create a meaningful name from the first query (first 50 characters)
        const chatName = content.length > 50 ? content.substring(0, 47) + '...' : content;
        try {
          await chatApi.renameChat(selectedChat.id, chatName);
          // Update local state
          setSelectedChat(prev => prev ? { ...prev, name: chatName } : null);
          setChats(prev => prev.map(chat => 
            chat.id === selectedChat.id 
              ? { ...chat, name: chatName, updated_at: new Date().toISOString() }
              : chat
          ));
        } catch (renameError) {
          console.error('Failed to auto-rename chat:', renameError);
          // Continue without failing the message send
        }
      } else {
        // Update chat updated_at timestamp
        setChats(prev => prev.map(chat => 
          chat.id === selectedChat.id 
            ? { ...chat, updated_at: new Date().toISOString() }
            : chat
        ));
      }
    } catch (err: any) {
      // Remove optimistic message on error
      setMessages(prev => prev.filter(msg => msg.id !== userMessage.id));
      setError(err.response?.data?.detail || 'Failed to send message');
    } finally {
      setLoading(false);
    }
  };

  const renameChat = async (chatId: string, newName: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      
      const updatedChat = await chatApi.renameChat(chatId, newName);
      
      setChats(prev => prev.map(chat => 
        chat.id === chatId ? updatedChat : chat
      ));
      
      if (selectedChat?.id === chatId) {
        setSelectedChat(updatedChat);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to rename chat');
    } finally {
      setLoading(false);
    }
  };

  const deleteChat = async (chatId: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      
      await chatApi.deleteChat(chatId);
      
      // Remove chat from local state
      setChats(prev => prev.filter(chat => chat.id !== chatId));
      
      // If the deleted chat was selected, clear selection
      if (selectedChat?.id === chatId) {
        setSelectedChat(null);
        setMessages([]);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete chat');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isAuthenticated) {
      fetchChats();
    } else {
      setChats([]);
      setSelectedChat(null);
      setMessages([]);
    }
  }, [isAuthenticated, fetchChats]);

  const value: ChatContextType = {
    chats,
    selectedChat,
    messages,
    loading,
    error,
    createChat,
    createChatAndSend,
    selectChat,
    sendMessage,
    renameChat,
    deleteChat,
    fetchChats,
  };

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>;
};

export const useChat = (): ChatContextType => {
  const context = useContext(ChatContext);
  if (context === undefined) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
};
