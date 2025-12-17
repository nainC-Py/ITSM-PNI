import React, { useState } from 'react';
import {
  Box,
  List,
  ListItem,
  ListItemButton,
  ListItemText,
  Button,
  Typography,
  IconButton,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Divider,
  Paper,
  Menu,
  MenuItem,
  DialogContentText,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  MoreVert as MoreVertIcon,
  Logout as LogoutIcon,
} from '@mui/icons-material';
import { useChat } from '../contexts/ChatContext';
import { useAuth } from '../contexts/AuthContext';
import { Chat } from '../types';

interface ChatSidebarProps {
  width: number;
  visible?: boolean;
}

const ChatSidebar: React.FC<ChatSidebarProps> = ({ width, visible = true }) => {
  const {
    chats,
    selectedChat,
    createChat,
    selectChat,
    renameChat,
    deleteChat,
    loading,
  } = useChat();
  
  const { user, logout } = useAuth();
  
  const [searchTerm, setSearchTerm] = useState('');
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingChat, setEditingChat] = useState<Chat | null>(null);
  const [deletingChat, setDeletingChat] = useState<Chat | null>(null);
  const [newChatName, setNewChatName] = useState('');
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [contextMenuChat, setContextMenuChat] = useState<Chat | null>(null);

  const filteredChats = chats.filter(chat =>
    chat.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleCreateChat = async () => {
    await createChat();
  };

  const handleChatSelect = async (chatId: string) => {
    await selectChat(chatId);
  };

  const handleRenameClick = (chat: Chat) => {
    setEditingChat(chat);
    setNewChatName(chat.name);
    setRenameDialogOpen(true);
    setAnchorEl(null);
  };

  const handleRenameSubmit = async () => {
    if (editingChat && newChatName.trim()) {
      await renameChat(editingChat.id, newChatName.trim());
      setRenameDialogOpen(false);
      setEditingChat(null);
      setNewChatName('');
    }
  };

  const handleRenameCancel = () => {
    setRenameDialogOpen(false);
    setEditingChat(null);
    setNewChatName('');
  };

  const handleDeleteClick = (chat: Chat) => {
    setDeletingChat(chat);
    setDeleteDialogOpen(true);
    setAnchorEl(null);
  };

  const handleDeleteConfirm = async () => {
    if (deletingChat) {
      await deleteChat(deletingChat.id);
      setDeleteDialogOpen(false);
      setDeletingChat(null);
    }
  };

  const handleDeleteCancel = () => {
    setDeleteDialogOpen(false);
    setDeletingChat(null);
  };

  const handleContextMenu = (event: React.MouseEvent<HTMLElement>, chat: Chat) => {
    event.preventDefault();
    event.stopPropagation();
    setAnchorEl(event.currentTarget);
    setContextMenuChat(chat);
  };

  const handleCloseContextMenu = () => {
    setAnchorEl(null);
    setContextMenuChat(null);
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 1) {
      return 'Today';
    } else if (diffDays === 2) {
      return 'Yesterday';
    } else if (diffDays <= 7) {
      return `${diffDays - 1} days ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  return (
    <Paper
      sx={{
        width,
        height: '100vh',
        display: 'flex',
        flexDirection: 'column',
        borderRadius: 0,
        borderRight: '1px solid #e9ecef',
        backgroundColor: '#ffffff',
        color: '#333333',
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {/* Header with ITSM CoPilot Branding */}
      <Box 
        sx={{ 
          p: 3, 
          borderBottom: '1px solid #e9ecef', 
          backgroundColor: '#ffffff',
          position: 'sticky',
          top: 0,
          zIndex: 10,
        }} 
      >
        {/* ITSM Co-Pilot Title with User Info and Logout */}
        <Box 
          sx={{ 
            mb: 3, 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'space-between',
          }} 
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Typography
              variant="h5"
              sx={{
              fontWeight: 800,
              color: '#082340',
              fontSize: '1.5rem',
              letterSpacing: '-0.5px',
              fontFamily: 'Gotham, system-ui, -apple-system, sans-serif',
              }}
            >
              ITSM
            </Typography>
            <Typography
              variant="h5"
              sx={{
              fontWeight: 800,
              color: '#F15840',
              fontSize: '1.5rem',
              letterSpacing: '-0.5px',
              fontFamily: 'Gotham, system-ui, -apple-system, sans-serif',
              }}
            >
              Co-Pilot
            </Typography>
          </Box>
          
          <IconButton
            onClick={logout}
            size="small"
            sx={{
              color: '#666666',
              '&:hover': {
                color: '#F15840',
                backgroundColor: 'rgba(241, 88, 64, 0.1)',
              },
            }}
            title={user?.email || "Logout"}
          >
            <LogoutIcon fontSize="small" />
          </IconButton>
        </Box>
        
        {/* User Email Display */}
        <Typography 
          variant="body2" 
          sx={{ 
            color: '#666666', 
            mb: 2, 
            textAlign: 'center',
            fontSize: '0.8rem',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}
        >
          {user?.email}
        </Typography>

        <Button
          fullWidth
          variant="contained"
          startIcon={<AddIcon sx={{ color: '#ffffff' }} />}
          onClick={handleCreateChat}
          disabled={loading}
          sx={{ 
            mb: 2,
            py: 1.2,
            backgroundColor: '#082340', 
            color: '#ffffff',
            borderRadius: 2,
            fontWeight: 500,
            fontSize: '0.875rem',
            textTransform: 'none',
            border: '1px solid transparent',
            transition: 'all 0.2s ease-in-out',
            '&:hover': {
              backgroundColor: '#D14535',
              transform: 'translateY(-1px)',
              boxShadow: '0 4px 12px rgba(241, 88, 64, 0.3)',
            },
            '&:disabled': {
              backgroundColor: '#e0e0e0',
              color: '#999999',
              transform: 'none',
              boxShadow: 'none',
            },
          }}
        >
          New
        </Button>

        <TextField
          fullWidth
          size="small"
          placeholder="Search chats..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          sx={{
            '& .MuiInputBase-input': {
              color: '#333333',
              fontSize: '0.875rem',
            },
            '& .MuiInputBase-input::placeholder': {
              color: '#999999',
              opacity: 1,
            },
            '& .MuiOutlinedInput-root': {
              backgroundColor: '#f8f9fa',
              borderRadius: 1.5,
              '& fieldset': {
                borderColor: '#e9ecef',
              },
              '&:hover fieldset': {
                borderColor: '#F15840',
              },
              '&.Mui-focused fieldset': {
                borderColor: '#F15840',
              },
            },
          }}
        />
      </Box>

      {/* Chat List */}
      <Box 
        sx={{ 
          flex: 1, 
          overflow: 'auto',
          '&::-webkit-scrollbar': {
            width: '8px',
          },
          '&::-webkit-scrollbar-track': {
            backgroundColor: '#f8f9fa',
          },
          '&::-webkit-scrollbar-thumb': {
            backgroundColor: 'rgba(241, 88, 64, 0.2)',
            borderRadius: '4px',
          },
          '&::-webkit-scrollbar-thumb:hover': {
            backgroundColor: 'rgba(241, 88, 64, 0.4)',
          },
        }}
      >
        <List sx={{ p: 0 }}>
          {filteredChats.map((chat) => (
            <ListItem key={chat.id} disablePadding>
              <ListItemButton
                selected={selectedChat?.id === chat.id}
                onClick={() => handleChatSelect(chat.id)}
                onContextMenu={(e) => handleContextMenu(e, chat)}
                sx={{
                  mx: 1,
                  mb: 0.5,
                  borderRadius: 1,
                  color: '#333333',
                  transition: 'all 0.2s ease-in-out',
                  '&.Mui-selected': {
                    backgroundColor: '#f8f9fa',
                    color: '#082340',
                    '&:hover': {
                      backgroundColor: '#f1f3f5',
                    },
                  },
                  '&:hover': {
                    backgroundColor: '#f8f9fa',
                  },
                }}
              >
                <ListItemText
                  primary={chat.name}
                  secondary={formatDate(chat.updated_at)}
                  primaryTypographyProps={{
                    noWrap: true,
                    fontSize: '0.9rem',
                    fontWeight: selectedChat?.id === chat.id ? 'bold' : 'normal',
                    color: selectedChat?.id === chat.id ? '#082340' : '#333333',
                  }}
                  secondaryTypographyProps={{
                    fontSize: '0.75rem',
                    color: selectedChat?.id === chat.id ? '#082340' : '#666666',
                  }}
                />
                <IconButton
                  size="small"
                  onClick={(e) => handleContextMenu(e, chat)}
                  sx={{ 
                    ml: 1,
                    color: selectedChat?.id === chat.id ? '#082340' : '#666666',
                    '&:hover': {
                      backgroundColor: 'rgba(241, 88, 64, 0.1)',
                    },
                  }}
                >
                  <MoreVertIcon fontSize="small" />
                </IconButton>
              </ListItemButton>
            </ListItem>
          ))}
          {filteredChats.length === 0 && (
            <Box sx={{ p: 3, textAlign: 'center' }}>
              <Typography sx={{ color: '#666666', fontSize: '0.9rem' }}>
                No chats found
              </Typography>
            </Box>
          )}
        </List>
      </Box>

      {/* Context Menu */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleCloseContextMenu}
        PaperProps={{
          sx: {
            backgroundColor: '#ffffff',
            color: '#333333',
            border: '1px solid #e9ecef',
            boxShadow: '0 2px 10px rgba(0,0,0,0.1)',
          },
        }}
      >
        <MenuItem
          onClick={() => {
            if (contextMenuChat) {
              handleRenameClick(contextMenuChat);
            }
          }}
          sx={{
            '&:hover': {
              backgroundColor: '#f8f9fa',
            },
          }}
        >
          <EditIcon sx={{ mr: 1, color: '#666666' }} fontSize="small" />
          Rename
        </MenuItem>
        <MenuItem
          onClick={() => {
            if (contextMenuChat) {
              handleDeleteClick(contextMenuChat);
            }
          }}
          sx={{ 
            color: '#ff6b6b',
            '&:hover': {
              backgroundColor: '#f8f9fa',
            },
          }}
        >
          <DeleteIcon sx={{ mr: 1 }} fontSize="small" />
          Delete
        </MenuItem>
      </Menu>

      {/* Rename Dialog */}
      <Dialog 
        open={renameDialogOpen} 
        onClose={handleRenameCancel}
        PaperProps={{
          sx: {
            backgroundColor: '#ffffff',
            color: '#333333',
            boxShadow: '0 4px 20px rgba(0,0,0,0.1)',
          },
        }}
      >
        <DialogTitle sx={{ color: '#082340' }}>Rename Chat</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Chat Name"
            fullWidth
            variant="outlined"
            value={newChatName}
            onChange={(e) => setNewChatName(e.target.value)}
            onKeyPress={(e) => {
              if (e.key === 'Enter') {
                handleRenameSubmit();
              }
            }}
            sx={{
              '& .MuiInputLabel-root': {
                color: '#666666',
              },
              '& .MuiInputBase-input': {
                color: '#333333',
              },
              '& .MuiOutlinedInput-root': {
                backgroundColor: '#f8f9fa',
                '& fieldset': {
                  borderColor: '#e9ecef',
                },
                '&:hover fieldset': {
                  borderColor: '#F15840',
                },
                '&.Mui-focused fieldset': {
                  borderColor: '#F15840',
                },
              },
            }}
          />
        </DialogContent>
        <DialogActions>
          <Button 
            onClick={handleRenameCancel}
            sx={{ color: '#666666' }}
          >
            Cancel
          </Button>
          <Button 
            onClick={handleRenameSubmit} 
            variant="contained"
            sx={{
              backgroundColor: '#F15840',
              '&:hover': {
                backgroundColor: '#D14535',
              },
            }}
          >
            Save
          </Button>
        </DialogActions>
      </Dialog>

      {/* Delete Confirmation Dialog */}
      <Dialog 
        open={deleteDialogOpen} 
        onClose={handleDeleteCancel}
        PaperProps={{
          sx: {
            backgroundColor: '#ffffff',
            color: '#333333',
            boxShadow: '0 4px 20px rgba(0,0,0,0.1)',
          },
        }}
      >
        <DialogTitle sx={{ color: '#082340' }}>Delete Chat</DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ color: '#666666' }}>
            Are you sure you want to delete "{deletingChat?.name}"? This action cannot be undone.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button 
            onClick={handleDeleteCancel}
            sx={{ color: '#666666' }}
          >
            Cancel
          </Button>
          <Button 
            onClick={handleDeleteConfirm} 
            variant="contained"
            sx={{
              backgroundColor: '#ff6b6b',
              '&:hover': {
                backgroundColor: '#ff5252',
              },
            }}
          >
            Delete
          </Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
};

export default ChatSidebar;
