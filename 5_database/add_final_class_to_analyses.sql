-- Agregar columna final_class a la tabla analyses
ALTER TABLE analyses 
  ADD COLUMN final_class ENUM('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo') DEFAULT NULL AFTER predicted_class;
