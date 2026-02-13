import React, { useState, useEffect } from 'react';
import {
    Dialog,
    DialogTitle,
    DialogContent,
    DialogActions,
    Button,
    Typography,
    Checkbox,
    Box,
    List,
    ListItem,
    ListItemButton,
    ListItemText,
    Alert,
    CircularProgress
} from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import api from '../api/axios';

interface ReplacedDrawing {
    filename: string;
    drawing_no: string;
    revision: string;
    date: string;
    description: string;
    remarks: string;
}

interface NotificationModalProps {
    open: boolean;
    onClose: () => void;
    replacedDrawings: ReplacedDrawing[];
    projectId: string;
    projectName: string;
}

const NotificationModal: React.FC<NotificationModalProps> = ({ open, onClose, replacedDrawings, projectId, projectName }) => {
    const [selectedDrawings, setSelectedDrawings] = useState<string[]>([]);
    const [sending, setSending] = useState(false);
    const [sent, setSent] = useState(false);
    const [successMessage, setSuccessMessage] = useState<string | null>(null);
    const [errorMessage, setErrorMessage] = useState<string | null>(null);

    useEffect(() => {
        if (open) {
            // Select all drawings by default - all replacements must be notified
            setSelectedDrawings(replacedDrawings.map(d => d.filename));
            setSent(false);
            setSuccessMessage(null);
            setErrorMessage(null);

            // Auto-send notification to admins immediately
            autoSendNotification();
        }
    }, [open]);

    const autoSendNotification = async () => {
        if (replacedDrawings.length === 0) return;

        setSending(true);
        setErrorMessage(null);

        try {
            const username = localStorage.getItem('username') || 'Unknown User';

            const response = await api.post('/api/send-replacement-notification', {
                project_id: projectId,
                project_name: projectName,
                replaced_by_username: username,
                replaced_drawings: replacedDrawings
            });

            const emailsSentTo = response.data.emails_sent_to || [];

            if (emailsSentTo.length > 0) {
                setSuccessMessage(
                    `Notification sent to ${emailsSentTo.length} admin(s): ${emailsSentTo.join(', ')}`
                );
            } else {
                setSuccessMessage('Notification processed. No admin emails configured.');
            }

            setSent(true);

        } catch (err: any) {
            console.error("Failed to send replacement notification", err);
            setErrorMessage(
                err.response?.data?.detail ||
                "Failed to send notification email. The admin will be notified on their next login."
            );
        } finally {
            setSending(false);
        }
    };

    const handleToggleDrawing = (filename: string) => {
        const currentIndex = selectedDrawings.indexOf(filename);
        const newChecked = [...selectedDrawings];

        if (currentIndex === -1) {
            newChecked.push(filename);
        } else {
            newChecked.splice(currentIndex, 1);
        }

        setSelectedDrawings(newChecked);
    };

    if (!open) return null;

    return (
        <Dialog
            open={open}
            onClose={sent ? onClose : undefined}
            maxWidth="md"
            fullWidth
            disableEscapeKeyDown={!sent}
        >
            <DialogTitle sx={{
                bgcolor: '#f59e0b',
                color: '#000',
                fontWeight: 700,
                display: 'flex',
                alignItems: 'center',
                gap: 1
            }}>
                ⚠️ Drawing Replacement Detected
            </DialogTitle>
            <DialogContent sx={{ mt: 2 }}>
                <Typography variant="body1" sx={{ mb: 2, color: 'text.secondary' }}>
                    The following drawings have been replaced or updated. Admin(s) are being notified automatically.
                </Typography>

                {/* Status Messages */}
                {sending && (
                    <Alert severity="info" sx={{ mb: 2 }} icon={<CircularProgress size={20} />}>
                        Sending notification to admin(s)...
                    </Alert>
                )}
                {successMessage && (
                    <Alert severity="success" sx={{ mb: 2 }} icon={<CheckCircleIcon />}>
                        {successMessage}
                    </Alert>
                )}
                {errorMessage && (
                    <Alert severity="error" sx={{ mb: 2 }}>
                        {errorMessage}
                    </Alert>
                )}

                {/* Replaced Drawings List */}
                <Box sx={{
                    maxHeight: 300,
                    overflow: 'auto',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: 2,
                    p: 1,
                    mb: 2,
                    bgcolor: 'rgba(0,0,0,0.1)'
                }}>
                    <List dense>
                        {replacedDrawings.map((drawing, index) => {
                            const labelId = `checkbox-list-label-${drawing.filename}-${index}`;
                            const isSelected = selectedDrawings.indexOf(drawing.filename) !== -1;
                            return (
                                <ListItem
                                    key={`${drawing.filename}-${index}`}
                                    disablePadding
                                    sx={{
                                        mb: 0.5,
                                        bgcolor: isSelected ? 'rgba(37, 99, 235, 0.08)' : 'transparent',
                                        borderRadius: 1,
                                    }}
                                >
                                    <ListItemButton onClick={() => handleToggleDrawing(drawing.filename)} dense>
                                        <Checkbox
                                            edge="start"
                                            checked={isSelected}
                                            tabIndex={-1}
                                            disableRipple
                                            inputProps={{ 'aria-labelledby': labelId }}
                                            sx={{ color: 'primary.main' }}
                                        />
                                        <ListItemText
                                            id={labelId}
                                            primary={
                                                <Typography variant="body2" fontWeight={600}>
                                                    📄 {drawing.filename}
                                                </Typography>
                                            }
                                            secondary={
                                                <Box component="span" sx={{ display: 'flex', gap: 2, mt: 0.5 }}>
                                                    <Typography variant="caption" color="text.secondary">
                                                        Drawing: {drawing.drawing_no || drawing.filename}
                                                    </Typography>
                                                    <Typography variant="caption" color="text.secondary">
                                                        Rev: {drawing.revision || 'N/A'}
                                                    </Typography>
                                                    <Typography variant="caption" color="text.secondary">
                                                        {drawing.description || ''}
                                                    </Typography>
                                                </Box>
                                            }
                                        />
                                    </ListItemButton>
                                </ListItem>
                            );
                        })}
                    </List>
                </Box>

                {/* Replaced By Info */}
                <Box sx={{
                    p: 2,
                    bgcolor: 'rgba(245, 158, 11, 0.1)',
                    borderRadius: 2,
                    border: '1px solid rgba(245, 158, 11, 0.2)'
                }}>
                    <Typography variant="body2" color="text.secondary">
                        <strong>Replaced by:</strong> {localStorage.getItem('username') || 'Unknown User'} &nbsp;|&nbsp;
                        <strong>Project:</strong> {projectName} &nbsp;|&nbsp;
                        <strong>Files replaced:</strong> {replacedDrawings.length}
                    </Typography>
                </Box>

            </DialogContent>
            <DialogActions sx={{ p: 2 }}>
                {/* No Cancel button - admin notification is mandatory */}
                <Button
                    onClick={onClose}
                    variant="contained"
                    color={sent ? "success" : "primary"}
                    startIcon={sent ? <CheckCircleIcon /> : (sending ? <CircularProgress size={20} color="inherit" /> : <SendIcon />)}
                    disabled={sending}
                >
                    {sending ? 'Notifying Admins...' : sent ? 'Done — Close' : 'Acknowledge'}
                </Button>
            </DialogActions>
        </Dialog>
    );
};

export default NotificationModal;
