package org.example.lab.booking;

import java.util.Map;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.server.ResponseStatusException;

@RestControllerAdvice
public class BookingErrorAdvice {
    // Expose only deliberate, safe contract messages, never arbitrary stack traces.
    @ExceptionHandler(ResponseStatusException.class)
    ResponseEntity<Map<String,String>> domainError(ResponseStatusException ex) {
        String reason = ex.getReason();
        if (reason == null || reason.isBlank()) reason = "Request could not be completed";
        return ResponseEntity.status(ex.getStatusCode()).body(Map.of("message", reason));
    }

    @ExceptionHandler({MissingServletRequestParameterException.class, HttpMessageNotReadableException.class})
    ResponseEntity<Map<String,String>> invalidRequest(Exception ex) {
        String reason = ex instanceof MissingServletRequestParameterException missing
            ? "Missing required query parameter: " + missing.getParameterName()
            : "Request body must contain valid JSON reservation fields";
        return ResponseEntity.badRequest().body(Map.of("message", reason));
    }
}
