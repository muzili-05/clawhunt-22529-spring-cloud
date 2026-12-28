package org.example.lab.booking;

import java.time.DateTimeException;
import java.time.LocalDate;
import java.util.*;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.http.*;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.server.ResponseStatusException;

@RestController
public class BookingController {
    private static final LocalDate FIRST_DATE=LocalDate.of(2030,5,1);
    private static final LocalDate LAST_DATE=LocalDate.of(2030,5,31);
    private final RestClient catalog;
    private final JdbcTemplate jdbc;
    public BookingController(RestClient catalogClient, JdbcTemplate jdbc) {
        this.catalog=catalogClient;
        this.jdbc=jdbc;
    }

    public record Envelope<T>(T data){}
    public record Device(String id,String name,List<String> slots){}
    public record Slot(String time, boolean available){}
    public record Equipment(String id,String name,List<Slot> slots){}
    public record Reservation(String id,String deviceId,String date,String slot){}
    public record Request(String deviceId,String date,String slot){}

    private static LocalDate requireDate(String date) {
        if(date==null || !date.matches("\\d{4}-\\d{2}-\\d{2}"))
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Date must use YYYY-MM-DD");
        try {
            LocalDate parsed=LocalDate.parse(date);
            if(parsed.isBefore(FIRST_DATE) || parsed.isAfter(LAST_DATE)) throw new DateTimeException("outside fixture");
            return parsed;
        } catch(DateTimeException e) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Date must be within May 2030");
        }
    }

    private List<Device> devices() {
        try {
            Device[] items=catalog.get().uri("/internal/equipment").retrieve().body(Device[].class);
            if(items==null) throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,"Catalog unavailable");
            return List.of(items);
        } catch(RestClientException e) {
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,"Catalog unavailable",e);
        }
    }

    private List<Reservation> reservations(LocalDate date) {
        return jdbc.query(
            "SELECT id,device_id,booking_date,slot FROM reservations WHERE booking_date=? ORDER BY device_id,slot",
            (rs,n)->new Reservation(rs.getString("id"),rs.getString("device_id"),
                rs.getObject("booking_date",LocalDate.class).toString(),rs.getString("slot")),date);
    }

    @GetMapping("/api/equipment")
    public Envelope<List<Equipment>> equipment(@RequestParam String date) {
        LocalDate day=requireDate(date);
        List<Device> catalogDevices=devices();
        Set<List<String>> occupied=new HashSet<>();
        for(Reservation r:reservations(day)) occupied.add(List.of(r.deviceId(),r.slot()));
        return new Envelope<>(catalogDevices.stream().map(d->new Equipment(d.id(),d.name(),
            d.slots().stream().map(s->new Slot(s,!occupied.contains(List.of(d.id(),s)))).toList())).toList());
    }

    @GetMapping("/api/reservations")
    public Envelope<List<Reservation>> getReservations(@RequestParam String date) {
        return new Envelope<>(reservations(requireDate(date)));
    }

    @PostMapping("/api/reservations")
    public ResponseEntity<Envelope<Reservation>> reserve(@RequestBody Request request) {
        // Validate against the catalog before issuing the atomic INSERT; database uniqueness, not a check-then-insert,
        // arbitrates the same device/date/slot race. A single INSERT is atomic in autocommit.
        if(request==null || request.deviceId()==null || request.deviceId().isBlank()
                || request.slot()==null || request.slot().isBlank()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"All fields required");
        }
        LocalDate date=requireDate(request.date());
        Device device=devices().stream().filter(d->d.id().equals(request.deviceId())).findFirst()
            .orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND,"Unknown equipment"));
        if(!device.slots().contains(request.slot()))
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid time slot");
        String id=UUID.randomUUID().toString();
        try {
            jdbc.update("INSERT INTO reservations (id,device_id,booking_date,slot) VALUES (?,?,?,?)",
                id,device.id(),date,request.slot());
        } catch(DuplicateKeyException e) {
            throw new ResponseStatusException(HttpStatus.CONFLICT,"Slot already reserved");
        }
        return ResponseEntity.status(HttpStatus.CREATED).body(new Envelope<>(new Reservation(id,device.id(),date.toString(),request.slot())));
    }
}
