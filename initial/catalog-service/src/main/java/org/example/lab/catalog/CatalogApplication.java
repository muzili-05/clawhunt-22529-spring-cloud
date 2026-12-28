package org.example.lab.catalog;

import java.util.List;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@SpringBootApplication
@RestController
public class CatalogApplication {
    public static void main(String[] args) { SpringApplication.run(CatalogApplication.class,args); }

    public record Equipment(String id,String name,List<String> slots) {}
    private static final List<String> SLOTS=List.of("09:00","10:00","11:00","14:00");

    @GetMapping("/internal/equipment")
    public List<Equipment> equipment() {
        return List.of(
            new Equipment("microscope-01","Microscope",SLOTS),
            new Equipment("oscilloscope-01","Oscilloscope",SLOTS),
            new Equipment("laser-01","Optics training kit",SLOTS));
    }
}
