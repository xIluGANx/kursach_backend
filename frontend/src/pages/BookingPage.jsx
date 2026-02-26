import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Container,
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Grid,
  Card,
  CardContent,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
  Stepper,
  Step,
  StepLabel,
} from '@mui/material';
import { LocalizationProvider, DateTimePicker } from '@mui/x-date-pickers';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';
import dayjs from 'dayjs';
import { bookingAPI } from '../api/apiClient';
import { useAuth } from '../context/AuthContext';

const BOOKING_TYPES = [
  { value: 'portrait', label: 'Портретная съёмка', price: 5000 },
  { value: 'wedding', label: 'Свадебная съёмка', price: 25000 },
  { value: 'event', label: 'Мероприятие', price: 10000 },
  { value: 'love_story', label: 'Love Story', price: 7000 },
  { value: 'family', label: 'Семейная съёмка', price: 8000 },
  { value: 'commercial', label: 'Коммерческая съёмка', price: 15000 },
  { value: 'other', label: 'Другое', price: 5000 },
];

const BookingPage = () => {
  const { photographerId } = useParams();
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAuth();
  const [activeStep, setActiveStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const [formData, setFormData] = useState({
    photographer_id: photographerId || '',
    booking_type: 'portrait',
    title: '',
    description: '',
    location: '',
    session_date: dayjs().add(1, 'day').hour(14).minute(0),
    duration_hours: 2,
    price: 5000,
    client_comment: '',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value,
    });

    // Обновление цены при выборе типа съёмки
    if (name === 'booking_type') {
      const selectedType = BOOKING_TYPES.find((t) => t.value === value);
      if (selectedType) {
        setFormData((prev) => ({
          ...prev,
          price: selectedType.price,
          title: prev.title || selectedType.label,
        }));
      }
    }
  };

  const handleDateChange = (newDate) => {
    setFormData({
      ...formData,
      session_date: newDate,
    });
  };

  const handleSubmit = async () => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await bookingAPI.createBooking({
        ...formData,
        session_date: formData.session_date.toISOString(),
      });
      setSuccess(true);
      setActiveStep(2);
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка при создании бронирования');
    } finally {
      setLoading(false);
    }
  };

  const steps = ['Детали съёмки', 'Подтверждение', 'Готово'];

  return (
    <LocalizationProvider dateAdapter={AdapterDayjs}>
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Typography variant="h3" align="center" gutterBottom>
          Бронирование съёмки
        </Typography>
        <Typography variant="h6" align="center" color="text.secondary" paragraph>
          Заполните форму для записи на съёмку
        </Typography>

        <Stepper activeStep={activeStep} sx={{ mt: 4, mb: 6 }}>
          {steps.map((label) => (
            <Step key={label}>
              <StepLabel>{label}</StepLabel>
            </Step>
          ))}
        </Stepper>

        {success ? (
          <Paper elevation={3} sx={{ p: 4, textAlign: 'center' }}>
            <Typography variant="h5" color="success.main" gutterBottom>
              ✓ Бронирование успешно создано!
            </Typography>
            <Typography paragraph>
              Фотограф получит уведомление и свяжется с вами для подтверждения деталей.
            </Typography>
            <Button variant="contained" onClick={() => navigate('/profile')}>
              Перейти в профиль
            </Button>
          </Paper>
        ) : (
          <Paper elevation={3} sx={{ p: 4 }}>
            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            {activeStep === 0 && (
              <Grid container spacing={3}>
                <Grid item xs={12}>
                  <FormControl fullWidth required>
                    <InputLabel>Тип съёмки</InputLabel>
                    <Select
                      name="booking_type"
                      value={formData.booking_type}
                      label="Тип съёмки"
                      onChange={handleChange}
                    >
                      {BOOKING_TYPES.map((type) => (
                        <MenuItem key={type.value} value={type.value}>
                          {type.label} — {type.price} ₽
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>

                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Название"
                    name="title"
                    value={formData.title}
                    onChange={handleChange}
                    required
                    placeholder="Например: Портретная съёмка в студии"
                  />
                </Grid>

                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Описание"
                    name="description"
                    value={formData.description}
                    onChange={handleChange}
                    multiline
                    rows={3}
                    placeholder="Опишите ваши пожелания к съёмке"
                  />
                </Grid>

                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Место проведения"
                    name="location"
                    value={formData.location}
                    onChange={handleChange}
                    placeholder="Адрес или название студии"
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <DateTimePicker
                    label="Дата и время съёмки"
                    value={formData.session_date}
                    onChange={handleDateChange}
                    minDateTime={dayjs().add(1, 'day')}
                    slotProps={{
                      textField: { fullWidth: true, required: true },
                    }}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <FormControl fullWidth required>
                    <InputLabel>Длительность (часов)</InputLabel>
                    <Select
                      name="duration_hours"
                      value={formData.duration_hours}
                      label="Длительность (часов)"
                      onChange={handleChange}
                    >
                      {[1, 2, 3, 4, 5, 6, 8, 10, 12].map((h) => (
                        <MenuItem key={h} value={h}>
                          {h} ч.
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>

                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Комментарий для фотографа"
                    name="client_comment"
                    value={formData.client_comment}
                    onChange={handleChange}
                    multiline
                    rows={2}
                    placeholder="Дополнительная информация"
                  />
                </Grid>
              </Grid>
            )}

            {activeStep === 1 && (
              <Box>
                <Typography variant="h6" gutterBottom>
                  Проверьте данные перед отправкой:
                </Typography>
                <Card variant="outlined" sx={{ mt: 2, bgcolor: 'grey.50' }}>
                  <CardContent>
                    <Typography>
                      <strong>Тип съёмки:</strong>{' '}
                      {BOOKING_TYPES.find((t) => t.value === formData.booking_type)?.label}
                    </Typography>
                    <Typography>
                      <strong>Дата и время:</strong>{' '}
                      {formData.session_date.format('DD.MM.YYYY HH:mm')}
                    </Typography>
                    <Typography>
                      <strong>Длительность:</strong> {formData.duration_hours} ч.
                    </Typography>
                    <Typography>
                      <strong>Место:</strong> {formData.location || 'Не указано'}
                    </Typography>
                    <Typography variant="h6" color="primary.main" sx={{ mt: 2 }}>
                      Стоимость: {formData.price} ₽
                    </Typography>
                  </CardContent>
                </Card>
              </Box>
            )}

            <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 4 }}>
              <Button
                disabled={activeStep === 0}
                onClick={() => setActiveStep((prev) => prev - 1)}
              >
                Назад
              </Button>
              <Box>
                {activeStep < 1 ? (
                  <Button
                    variant="contained"
                    onClick={() => setActiveStep((prev) => prev + 1)}
                    disabled={!formData.title || !formData.session_date}
                  >
                    Далее
                  </Button>
                ) : (
                  <Button
                    variant="contained"
                    onClick={handleSubmit}
                    disabled={loading || !isAuthenticated}
                  >
                    {loading ? 'Отправка...' : !isAuthenticated ? 'Войдите для бронирования' : 'Подтвердить бронирование'}
                  </Button>
                )}
              </Box>
            </Box>
          </Paper>
        )}
      </Container>
    </LocalizationProvider>
  );
};

export default BookingPage;
