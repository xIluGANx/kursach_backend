import { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  IconButton,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  PhotoCamera as PhotoCameraIcon,
} from '@mui/icons-material';
import { useAuth } from '../context/AuthContext';
import { portfolioAPI, bookingAPI } from '../api/apiClient';

const DashboardPage = () => {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState(0);
  const [bookings, setBookings] = useState([]);
  const [photos, setPhotos] = useState([]);
  const [albums, setAlbums] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [uploadDialog, setUploadDialog] = useState(false);
  const [uploadData, setUploadData] = useState({
    title: '',
    description: '',
    category: 'portrait',
    tags: '',
    is_public: true,
  });
  const [selectedFile, setSelectedFile] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [bookingsRes, photosRes, albumsRes, statsRes] = await Promise.all([
        bookingAPI.getBookings({ photographer_id: user?.id, limit: 50 }),
        portfolioAPI.getPhotos({ photographer_id: user?.id, limit: 50 }),
        portfolioAPI.getAlbums({ photographer_id: user?.id, limit: 50 }),
        bookingAPI.getPhotographerStats(user?.id),
      ]);

      setBookings(bookingsRes.data.bookings);
      setPhotos(photosRes.data.photos);
      setAlbums(albumsRes.data.albums);
      setStats(statsRes.data);
    } catch (error) {
      console.error('Ошибка загрузки данных:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('title', uploadData.title);
    formData.append('description', uploadData.description);
    formData.append('category', uploadData.category);
    formData.append('tags', uploadData.tags);
    formData.append('is_public', uploadData.is_public);

    try {
      await portfolioAPI.uploadPhoto(formData);
      setUploadDialog(false);
      setSelectedFile(null);
      setUploadData({
        title: '',
        description: '',
        category: 'portrait',
        tags: '',
        is_public: true,
      });
      loadData();
    } catch (error) {
      console.error('Ошибка загрузки фото:', error);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: 'warning',
      confirmed: 'info',
      in_progress: 'primary',
      completed: 'success',
      cancelled: 'error',
      rejected: 'error',
    };
    return colors[status] || 'default';
  };

  const getStatusLabel = (status) => {
    const labels = {
      pending: 'Ожидает',
      confirmed: 'Подтверждено',
      in_progress: 'В работе',
      completed: 'Завершено',
      cancelled: 'Отменено',
      rejected: 'Отклонено',
    };
    return labels[status] || status;
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
        <Typography variant="h3">Кабинет фотографа</Typography>
        <Button
          variant="contained"
          startIcon={<PhotoCameraIcon />}
          onClick={() => setUploadDialog(true)}
        >
          Загрузить фото
        </Button>
      </Box>

      {/* Статистика */}
      {stats && (
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card className="stat-card">
              <div className="stat-value">{stats.total_bookings}</div>
              <div className="stat-label">Всего заказов</div>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card className="stat-card">
              <div className="stat-value">{stats.completed_bookings}</div>
              <div className="stat-label">Завершено</div>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card className="stat-card">
              <div className="stat-value">{stats.average_rating}</div>
              <div className="stat-label">Средний рейтинг</div>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card className="stat-card">
              <div className="stat-value">{stats.total_reviews}</div>
              <div className="stat-label">Отзывов</div>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Вкладки */}
      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={activeTab} onChange={(e, v) => setActiveTab(v)}>
          <Tab label={`Заказы (${bookings.length})`} />
          <Tab label={`Фотографии (${photos.length})`} />
          <Tab label={`Альбомы (${albums.length})`} />
        </Tabs>
      </Box>

      {/* Заказы */}
      {activeTab === 0 && (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Клиент</TableCell>
                <TableCell>Тип</TableCell>
                <TableCell>Дата</TableCell>
                <TableCell>Статус</TableCell>
                <TableCell>Цена</TableCell>
                <TableCell>Действия</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {bookings.map((booking) => (
                <TableRow key={booking.id}>
                  <TableCell>{booking.client_name}</TableCell>
                  <TableCell>{booking.booking_type}</TableCell>
                  <TableCell>
                    {new Date(booking.session_date).toLocaleDateString('ru-RU')}
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={getStatusLabel(booking.status)}
                      color={getStatusColor(booking.status)}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>{booking.price} ₽</TableCell>
                  <TableCell>
                    <Button
                      size="small"
                      variant="outlined"
                      onClick={() => {
                        if (booking.status === 'pending') {
                          bookingAPI.updateBookingStatus(booking.id, { status: 'confirmed' });
                          loadData();
                        }
                      }}
                    >
                      Подтвердить
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      {/* Фотографии */}
      {activeTab === 1 && (
        <Grid container spacing={3}>
          {photos.map((photo) => (
            <Grid item xs={12} sm={6} md={4} key={photo.id}>
              <Card>
                <CardMedia
                  component="img"
                  height="200"
                  image={photo.file_path || '/placeholder.jpg'}
                  alt={photo.title}
                />
                <CardContent>
                  <Typography variant="subtitle1">{photo.title}</Typography>
                  <Typography variant="body2" color="text.secondary">
                    {photo.category} • {photo.views_count} просмотров
                  </Typography>
                </CardContent>
                <CardActions>
                  <Button size="small" startIcon={<EditIcon />}>
                    Редактировать
                  </Button>
                  <Button size="small" color="error" startIcon={<DeleteIcon />}>
                    Удалить
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {/* Альбомы */}
      {activeTab === 2 && (
        <Grid container spacing={3}>
          {albums.map((album) => (
            <Grid item xs={12} sm={6} md={4} key={album.id}>
              <Card>
                <CardContent>
                  <Typography variant="h6">{album.title}</Typography>
                  <Typography variant="body2" color="text.secondary">
                    {album.photos_count} фото • {album.category}
                  </Typography>
                </CardContent>
                <CardActions>
                  <Button size="small">Открыть</Button>
                  <Button size="small">Редактировать</Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {/* Диалог загрузки фото */}
      <Dialog open={uploadDialog} onClose={() => setUploadDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Загрузка фотографии</DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="Название"
            value={uploadData.title}
            onChange={(e) => setUploadData({ ...uploadData, title: e.target.value })}
            margin="normal"
            required
          />
          <TextField
            fullWidth
            label="Описание"
            value={uploadData.description}
            onChange={(e) => setUploadData({ ...uploadData, description: e.target.value })}
            margin="normal"
            multiline
            rows={2}
          />
          <TextField
            fullWidth
            label="Категория"
            select
            SelectProps={{ native: true }}
            value={uploadData.category}
            onChange={(e) => setUploadData({ ...uploadData, category: e.target.value })}
            margin="normal"
          >
            <option value="portrait">Портрет</option>
            <option value="wedding">Свадьба</option>
            <option value="event">Мероприятие</option>
            <option value="landscape">Пейзаж</option>
            <option value="fashion">Fashion</option>
            <option value="commercial">Коммерция</option>
            <option value="other">Другое</option>
          </TextField>
          <TextField
            fullWidth
            label="Теги (через запятую)"
            value={uploadData.tags}
            onChange={(e) => setUploadData({ ...uploadData, tags: e.target.value })}
            margin="normal"
          />
          <input
            type="file"
            accept="image/*"
            onChange={(e) => setSelectedFile(e.target.files[0])}
            style={{ marginTop: 16 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setUploadDialog(false)}>Отмена</Button>
          <Button onClick={handleUpload} variant="contained" disabled={!selectedFile || !uploadData.title}>
            Загрузить
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default DashboardPage;
